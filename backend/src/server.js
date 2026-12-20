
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

// CORS
const allowedOrigins = (
    process.env.CORS_ORIGIN ||
    "http://localhost:5173,http://127.0.0.1:5173"
)
    .split(",")
    .map((origin) => origin.trim().replace(/\/$/, ""))
    .filter(Boolean);

// Database configuration
const databaseUrl = process.env.DATABASE_URL;

if (process.env.VERCEL && !databaseUrl) {
    throw new Error(
        "DATABASE_URL wajib diatur pada environment Vercel."
    );
}

let databaseHost = process.env.DB_HOST || "localhost";
let databasePort = Number(process.env.DB_PORT) || 5432;
let databaseName = process.env.DB_NAME || "javara_db";
let sslMode = "not specified";

if (databaseUrl) {
    try {
        const parsedUrl = new URL(databaseUrl);

        databaseHost = parsedUrl.hostname;
        databasePort = Number(parsedUrl.port) || 5432;
        databaseName = parsedUrl.pathname.replace("/", "");
        sslMode = parsedUrl.searchParams.get("sslmode") || "not specified";
    } catch (error) {
        throw new Error("Format DATABASE_URL tidak valid.");
    }
}

// PostgreSQL Pool
const pool = new Pool(
    databaseUrl
        ? {
            connectionString: databaseUrl,
            max: 1,
            idleTimeoutMillis: 30000,
            connectionTimeoutMillis: 15000,
        }
        : {
            host: databaseHost,
            port: databasePort,
            user: process.env.DB_USER || "postgres",
            password: process.env.DB_PASSWORD || "postgres",
            database: databaseName,
            max: 5,
            idleTimeoutMillis: 30000,
            connectionTimeoutMillis: 15000,
        }
);

// Database connection diagnostics
function logDatabaseError(error, context) {
    console.error("DATABASE CONNECTION DIAGNOSTIC:", {
        context,
        code: error.code || null,
        message: error.message || null,
        address: error.address || null,
        port: error.port || null,
        syscall: error.syscall || null,
        hostname: databaseHost,
        configuredPort: databasePort,
        database: databaseName,
        sslMode,
        databaseUrlConfigured: Boolean(databaseUrl),
    });
}

// Pool error handler
pool.on("error", (error) => {
    logDatabaseError(error, "Unexpected PostgreSQL pool error");
});

// Middleware
app.use(helmet());

app.use(cors({
    origin(origin, callback) {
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

// Database available through app.locals.db
app.locals.db = pool;

// Root endpoint
app.get("/", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend API is running!",
    });
});

// Server health check
app.get("/api/health", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend is running!",
    });
});

// Database health check
app.get("/api/health/db", async (req, res) => {
    try {
        await pool.query("SELECT 1");

        res.json({
            status: "success",
            database: "connected",
        });
    } catch (error) {
        logDatabaseError(error, "Database health check failed");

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

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        status: "error",
        message: "Endpoint API tidak ditemukan.",
        path: req.originalUrl,
    });
});

// Global error handler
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

// Vercel export
module.exports = app;
