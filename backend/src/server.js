
const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const { Pool } = require("pg");
require("dotenv").config({ override: true });
const eventsRouter = require("./routes/events");
const participantsRouter = require("./routes/participants");
const statsRouter = require("./routes/stats");
const activityRouter = require("./routes/activity");
const { router: authRouter } = require("./routes/auth");
const aiContentRouter = require("./routes/ai-content");
const usersRouter = require("./routes/users");
const recommendationsRouter = require("./routes/recommendations");

const app = express();
const PORT = Number(process.env.PORT) || 5001;
const allowedOrigins = (process.env.CORS_ORIGIN || "http://localhost:5173,http://127.0.0.1:5173")
    .split(",")
    .map((origin) => origin.trim())
    .filter(Boolean);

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
    origin(origin, callback) {
        if (!origin || allowedOrigins.includes(origin)) return callback(null, true);
        return callback(new Error("Origin tidak diizinkan oleh CORS."));
    }
}));
app.use(express.json());
app.locals.db = pool;
app.use("/api/events", eventsRouter);
app.use("/api/participants", participantsRouter);
app.use("/api/stats", statsRouter);
app.use("/api/activity", activityRouter);
app.use("/api/auth", authRouter);
app.use("/api/ai-content", aiContentRouter);
app.use("/api/users", usersRouter);
app.use("/api/recommendations", recommendationsRouter);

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
    app.listen(PORT, (error) => {
        if (error) {
            console.error(`Backend gagal berjalan pada port ${PORT}: ${error.message}`);
            process.exitCode = 1;
            return;
        }
        console.log(`Server berjalan di http://localhost:${PORT}`);
    });
}

module.exports = app;
