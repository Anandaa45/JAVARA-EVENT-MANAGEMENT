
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

// ==========================================
// CORS CONFIGURATION
// ==========================================

const defaultAllowedOrigins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://javaraeventmanagement.vercel.app"
];

const environmentOrigins = (
    process.env.CORS_ORIGIN || ""
)
    .split(",")
    .map((origin) => origin.trim().replace(/\/$/, ""))
    .filter(Boolean);

const allowedOrigins = [
    ...new Set([
        ...defaultAllowedOrigins,
        ...environmentOrigins
    ])
];

console.log("[CORS] Allowed origins:", allowedOrigins);

const corsOptions = {
    origin(origin, callback) {
        if (!origin) {
            return callback(null, true);
        }

        const normalizedOrigin = origin.replace(/\/$/, "");

        if (allowedOrigins.includes(normalizedOrigin)) {
            return callback(null, true);
        }

        console.error("[CORS BLOCKED]", normalizedOrigin);

        return callback(null, false);
    },

    credentials: true,

    methods: [
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS"
    ],

    allowedHeaders: [
        "Content-Type",
        "Authorization"
    ],

    optionsSuccessStatus: 204
};

// ==========================================
// DATABASE CONFIGURATION
// ==========================================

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

        sslMode =
            parsedUrl.searchParams.get("sslmode") || "not specified";

    } catch (error) {
        throw new Error("Format DATABASE_URL tidak valid.");
    }
}

// ==========================================
// POSTGRESQL CONNECTION POOL
// ==========================================

const pool = new Pool(
    databaseUrl
        ? {
            connectionString: databaseUrl,
            max: 1,
            idleTimeoutMillis: 30000,
            connectionTimeoutMillis: 20000,
            keepAlive: true
        }
        : {
            host: databaseHost,
            port: databasePort,
            user: process.env.DB_USER || "postgres",
            password: process.env.DB_PASSWORD || "postgres",
            database: databaseName,
            max: 5,
            idleTimeoutMillis: 30000,
            connectionTimeoutMillis: 20000,
            keepAlive: true
        }
);

// ==========================================
// DATABASE ERROR DIAGNOSTICS
// ==========================================

function logDatabaseError(error, context) {
    const diagnostic = {
        context: context || "Unknown database error",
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
        timestamp: new Date().toISOString()
    };

    console.error(
        "[DATABASE CONNECTION DIAGNOSTIC] " +
        JSON.stringify(diagnostic)
    );
}

pool.on("error", (error) => {
    logDatabaseError(
        error,
        "Unexpected PostgreSQL pool error"
    );
});

// ==========================================
// MIDDLEWARE
// ==========================================

// CORS must run before other middleware.
app.use(cors(corsOptions));

// Helmet after CORS.
app.use(helmet());

// JSON request parser.
app.use(express.json({ limit: "1mb" }));

// Make database available to all route handlers.
app.locals.db = pool;

// ==========================================
// ROOT ENDPOINT
// ==========================================

app.get("/", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend API is running!"
    });
});

// ==========================================
// SERVER HEALTH CHECK
// ==========================================

app.get("/api/health", (req, res) => {
    res.status(200).json({
        status: "success",
        message: "JAVARA Backend is running!"
    });
});

// ==========================================
// DATABASE HEALTH CHECK
// ==========================================

app.get("/api/health/db", async (req, res) => {
    try {
        const result = await pool.query(
            "SELECT NOW() AS server_time"
        );

        res.status(200).json({
            status: "success",
            database: "connected",
            serverTime: result.rows[0].server_time
        });

    } catch (error) {
        logDatabaseError(
            error,
            "Database health check failed"
        );

        res.status(503).json({
            status: "error",
            database: "unavailable",
            code: error.code || "UNKNOWN",
            message: "PostgreSQL belum dapat diakses."
        });
    }
});

// ==========================================
// API ROUTES
// ==========================================

app.use("/api/events", eventsRouter);
app.use("/api/participants", participantsRouter);
app.use("/api/stats", statsRouter);
app.use("/api/activity", activityRouter);
app.use("/api/auth", authRouter);
app.use("/api/ai-content", aiContentRouter);
app.use("/api/users", usersRouter);
app.use("/api/recommendations", recommendationsRouter);

// ==========================================
// 404 HANDLER
// ==========================================

app.use((req, res) => {
    res.status(404).json({
        status: "error",
        message: "Endpoint API tidak ditemukan.",
        path: req.originalUrl
    });
});

// ==========================================
// GLOBAL ERROR HANDLER
// ==========================================

app.use((error, req, res, next) => {
    console.error("API error:", error.message);

    if (res.headersSent) {
        return next(error);
    }

    res.status(500).json({
        status: "error",
        message: "Terjadi kesalahan pada server."
    });
});

// ==========================================
// LOCAL DEVELOPMENT
// ==========================================

if (require.main === module) {
    app.listen(PORT, () => {
        console.log(
            `JAVARA Backend berjalan di http://localhost:${PORT}`
        );
    });
}

// ==========================================
// VERCEL EXPORT
// ==========================================

module.exports = app;
