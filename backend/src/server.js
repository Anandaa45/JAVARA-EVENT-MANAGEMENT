
const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const { Pool } = require("pg");

require("dotenv").config();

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

// Konfigurasi CORS
const allowedOrigins = (
    process.env.CORS_ORIGIN ||
    "http://localhost:5173,http://127.0.0.1:5173"
)
    .split(",")
    .map((origin) => origin.trim().replace(/\/$/, ""))
    .filter(Boolean);

// Koneksi PostgreSQL
const databaseUrl = process.env.DATABASE_URL;

if (process.env.VERCEL && !databaseUrl) {
    throw new Error("DATABASE_URL wajib diatur pada environment Vercel.");
}

const databaseHost = databaseUrl
    ? new URL(databaseUrl).hostname
    : process.env.DB_HOST || "localhost";

// Keep the function-local pool small when using the remote Neon URL.

const pool = new Pool(
    databaseUrl
        ? {
            connectionString: databaseUrl,
            max: 1,
            idleTimeoutMillis: 30000,
            connectionTimeoutMillis: 10000,
        }
        : {
            host: process.env.DB_HOST || "localhost",
            port: Number(process.env.DB_PORT) || 5432,
            user: process.env.DB_USER || "postgres",
            password: process.env.DB_PASSWORD || "postgres",
            database: process.env.DB_NAME || "javara_db",
            max: 5,
            idleTimeoutMillis: 30000,
            connectionTimeoutMillis: 10000,
        }
);

// Menangani error koneksi pool
pool.on("error", (error) => {
    console.error(
        "Unexpected PostgreSQL pool error:",
        error.code || error.message
    );
});

// Middleware
app.use(helmet());

app.use(cors({
    origin(origin, callback) {
        // Mengizinkan request tanpa Origin, misalnya health check.
        if (!origin) {
            return callback(null, true);
        }

        const normalizedOrigin = origin.replace(/\/$/, "");

        if (allowedOrigins.includes(normalizedOrigin)) {
            return callback(null, true);
        }

        return callback(
            new Error("Origin tidak diizinkan oleh CORS.")
        );
    },
}));

app.use(express.json({ limit: "1mb" }));

// Database tersedia melalui app.locals.db
app.locals.db = pool;

// Root endpoint
app.get("/", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend API is running!",
    });
});

// Health check server
app.get("/api/health", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend is running!",
    });
});

// Health check database
app.get("/api/health/db", async (req, res) => {
    try {
        await pool.query("SELECT 1");

        res.json({
            status: "success",
            database: "connected",
        });
    } catch (error) {
        console.error(
            `Database health check failed (host=${databaseHost}):`,
            error.code || error.message
        );

        res.status(503).json({
            status: "error",
            database: "unavailable",
            message: "PostgreSQL belum dapat diakses.",
        });
    }
});

// API Routes
app.use("/api/events", eventsRouter);
app.use("/api/participants", participantsRouter);
app.use("/api/stats", statsRouter);
app.use("/api/activity", activityRouter);
app.use("/api/auth", authRouter);
app.use("/api/ai-content", aiContentRouter);
app.use("/api/users", usersRouter);
app.use("/api/recommendations", recommendationsRouter);

// Route tidak ditemukan
app.use((req, res) => {
    res.status(404).json({
        status: "error",
        message: "Endpoint API tidak ditemukan.",
        path: req.originalUrl,
    });
});

// Error handler
app.use((error, req, res, next) => {
    console.error("API error:", error.message);

    if (res.headersSent) {
        return next(error);
    }

    res.status(500).json({
        status: "error",
        message: "Terjadi kesalahan pada server.",
    });
});

// Local development
if (require.main === module) {
    app.listen(PORT, () => {
        console.log(
            `JAVARA Backend berjalan di http://localhost:${PORT}`
        );
    });
}

// Export untuk Vercel
module.exports = app;
