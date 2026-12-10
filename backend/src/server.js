
const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const { Pool } = require("pg");
const eventsRouter = require("./routes/events");
const participantsRouter = require("./routes/participants");
const statsRouter = require("./routes/stats");
const activityRouter = require("./routes/activity");
const { router: authRouter } = require("./routes/auth");
const aiContentRouter = require("./routes/ai-content");
require("dotenv").config({ override: true });

const app = express();
const PORT = Number(process.env.PORT) || 5000;

const pool = new Pool({
    host: process.env.DB_HOST || "localhost",
    port: Number(process.env.DB_PORT) || 5432,
    user: process.env.DB_USER || "postgres",
    password: process.env.DB_PASSWORD || undefined,
    database: process.env.DB_NAME || "javara_db",
    connectionTimeoutMillis: 3000,
});

app.use(helmet());
app.use(cors({
    origin: "http://localhost:5173"
}));
app.use(express.json());
app.locals.db = pool;
app.use("/api/events", eventsRouter);
app.use("/api/participants", participantsRouter);
app.use("/api/stats", statsRouter);
app.use("/api/activity", activityRouter);
app.use("/api/auth", authRouter);
app.use("/api/ai-content", aiContentRouter);

// API pengecekan server
app.get("/api/health", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend is running!"
    });
});

app.get("/api/health/db", async (req, res) => {
    try {
        await pool.query("SELECT 1");
        res.json({ status: "success", database: "connected" });
    } catch (error) {
        console.error(`Database health check failed: ${error.code || error.message}`);
        res.status(503).json({
            status: "error",
            database: "unavailable",
            message: "PostgreSQL belum dapat diakses.",
        });
    }
});

app.on("close", () => pool.end());

if (require.main === module) {
    app.listen(PORT, () => {
        console.log(`Server berjalan di http://localhost:${PORT}`);
    });
}

module.exports = app;
