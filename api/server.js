const express = require('express');
const multer = require('multer');
const { v4: uuidv4 } = require('uuid');
const Redis = require('ioredis');
const { parse } = require('csv-parse');
const fs = require('fs');
const path = require('path');

// --- Setup ---
const app = express();
const cors = require('cors');
app.use(cors());
const redis = new Redis({ 
    host: process.env.REDIS_HOST || 'localhost', 
    port: process.env.REDIS_PORT || 6379 
});

// --- File Upload Setup ---
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, 'uploads/');
    },
    filename: (req, file, cb) => {
        cb(null, `${Date.now()}-${file.originalname}`);
    }
});
const upload = multer({ storage });

app.use(express.json());

// ----------------------------------------
// ROUTE 1: POST /api/simulate
// Accepts a CSV file upload
// Pushes each row as a job into Redis
// Returns 202 immediately with a job_id
// ----------------------------------------
app.post('/api/simulate', upload.single('file'), async (req, res) => {
    const batchId = uuidv4();
    const filePath = req.file.path;
    const jobs = [];

    console.log(`\n→ Received file: ${req.file.originalname}`);
    console.log(`→ Batch ID: ${batchId}`);

    try {
        // Read entire file first then parse
        const fileContent = fs.readFileSync(filePath, 'utf8');
        
        const records = await new Promise((resolve, reject) => {
            parse(fileContent, {
                columns: true,
                skip_empty_lines: true,
                bom: true
            }, (err, records) => {
                if (err) reject(err);
                else resolve(records);
            });
        });

        console.log(`→ Parsed ${records.length} rows`);
        console.log(`→ First row:`, records[0]);

        for (const row of records) {
            const job = {
                job_id:         uuidv4(),
                batch_id:       batchId,
                sensor_id:      row.sensor_id,
                T:              parseFloat(row.T),
                P:              parseFloat(row.P),
                RH:             parseFloat(row.RH),
                mass_flow_rate: row.mass_flow_rate ? parseFloat(row.mass_flow_rate) : null
            };
            jobs.push(job);
        }

        // Store batch info in Redis
        await redis.hset(`batch:${batchId}`, {
            total:     jobs.length,
            processed: 0,
            status:    'processing',
            started_at: Date.now()
        });

        // Push each job into Redis queue
        for (const job of jobs) {
            await redis.rpush('sensor-jobs-raw', JSON.stringify(job));
            console.log(`→ Pushed job for ${job.sensor_id}`);
        }

        console.log(`→ Total jobs pushed: ${jobs.length}`);

        // Delete temp file
        fs.unlinkSync(filePath);

        res.status(202).json({
            message:    'File received. Processing in background.',
            batch_id:   batchId,
            total:      jobs.length,
            status_url: `/api/status/${batchId}`
        });

    } catch (err) {
        console.error('Error processing file:', err);
        res.status(500).json({ error: err.message });
    }
});
// ----------------------------------------
// ROUTE 2: GET /api/status/:batch_id
// Returns how many jobs have been processed
// ----------------------------------------
app.get('/api/status/:batch_id', async (req, res) => {
    const { batch_id } = req.params;
    const data = await redis.hgetall(`batch:${batch_id}`);

    if (!data || Object.keys(data).length === 0) {
        return res.status(404).json({ error: 'Batch ID not found' });
    }

    const total      = parseInt(data.total);
    const processed  = parseInt(data.processed);
    const percent    = total > 0 ? ((processed / total) * 100).toFixed(1) : 0;
    const startedAt  = parseInt(data.started_at);
    const now        = Date.now();
    const elapsedMs  = now - startedAt;
    const elapsedSec = (elapsedMs / 1000).toFixed(1);
    const ratePerSec = elapsedSec > 0 
        ? Math.round(processed / elapsedSec) 
        : 0;

    const isCompleted = processed >= total;

    // Store completion time the first time it completes
    if (isCompleted && !data.completed_at) {
        await redis.hset(`batch:${batch_id}`, 
            'completed_at', Date.now()
        );
    }

    const completedAt    = data.completed_at 
        ? parseInt(data.completed_at) 
        : null;
    const totalTimeSec   = completedAt 
        ? ((completedAt - startedAt) / 1000).toFixed(2) 
        : elapsedSec;
    const finalRate      = completedAt
        ? Math.round(total / totalTimeSec)
        : ratePerSec;

    res.json({
        batch_id,
        total,
        processed,
        percent:        `${percent}%`,
        status:         isCompleted ? 'completed' : 'processing',
        elapsed_sec:    parseFloat(totalTimeSec),
        rate_per_sec:   finalRate,
        started_at:     new Date(startedAt).toISOString()
    });
});
// ----------------------------------------
// ROUTE 3: GET /api/results/:batch_id
// Returns all computed results for a batch
app.get('/api/results/:batch_id', async (req, res) => {
    const { batch_id } = req.params;
    
    // Get batch info
    const batchData = await redis.hgetall(`batch:${batch_id}`);
    
    if (!batchData || Object.keys(batchData).length === 0) {
        return res.status(404).json({ error: 'Batch ID not found' });
    }

    // Use SCAN instead of KEYS — much faster
    let cursor = '0';
    const keys = [];
    
    do {
        const result = await redis.scan(
            cursor,
            'MATCH', `results:*:${batch_id}`,
            'COUNT', 100
        );
        cursor = result[0];
        keys.push(...result[1]);
        
        // Stop after collecting 100 keys
        if (keys.length >= 100) break;
        
    } while (cursor !== '0');

    if (keys.length === 0) {
        return res.status(404).json({ error: 'No results found' });
    }

    const results = [];
    for (const key of keys) {
        const data = await redis.hgetall(key);
        results.push(data);
    }

    res.json({
        batch_id,
        total_results: parseInt(batchData.total),
        shown:         results.length,
        results
    });
});

// --- Start Server ---
const PORT = 3000;
app.listen(PORT, () => {
    console.log(`API server running on http://localhost:${PORT}`);
    console.log(`Routes:`);
    console.log(`  POST http://localhost:${PORT}/api/simulate`);
    console.log(`  GET  http://localhost:${PORT}/api/status/:batch_id`);
    console.log(`  GET  http://localhost:${PORT}/api/results/:batch_id`);
});

const { spawn } = require('child_process');

// Store active worker processes
const activeWorkers = [];

// GET /api/workers — returns current worker count and info
app.get('/api/workers', (req, res) => {
    res.json({
        count: activeWorkers.length,
        workers: activeWorkers.map(w => ({
            pid:    w.pid,
            status: 'running'
        }))
    });
});

// POST /api/workers/add — starts one new worker
app.post('/api/workers/add', (req, res) => {
    if (activeWorkers.length >= 8) {
        return res.status(400).json({ 
            error: 'Maximum 8 workers allowed' 
        });
    }

    const workerPath = path.join(
        __dirname, 
        '..', 
        'raw_worker.py'
    );

    const worker = spawn('python', [workerPath], {
        stdio: 'inherit'
    });

    worker.on('exit', (code) => {
        const index = activeWorkers.findIndex(w => w.pid === worker.pid);
        if (index !== -1) activeWorkers.splice(index, 1);
        console.log(`Worker ${worker.pid} exited with code ${code}`);
    });

    activeWorkers.push(worker);
    console.log(`Started worker PID: ${worker.pid}`);

    res.json({
        message: 'Worker started',
        pid:     worker.pid,
        count:   activeWorkers.length
    });
});

// POST /api/workers/remove — stops one worker
app.post('/api/workers/remove', (req, res) => {
    if (activeWorkers.length === 0) {
        return res.status(400).json({ 
            error: 'No workers to stop' 
        });
    }

    const worker = activeWorkers.pop();
    worker.kill();
    console.log(`Stopped worker PID: ${worker.pid}`);

    res.json({
        message: 'Worker stopped',
        pid:     worker.pid,
        count:   activeWorkers.length
    });
});