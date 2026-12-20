
const fs = require("fs");
const path = require("path");
const { Pool } = require("pg");

require("dotenv").config();

const databaseUrl = process.env.DATABASE_URL;

const pool = new Pool(
    databaseUrl
        ? {
            connectionString: databaseUrl,
            max: 5,
            connectionTimeoutMillis: 10000,
        }
        : {
            host: process.env.DB_HOST || "localhost",
            port: Number(process.env.DB_PORT) || 5432,
            user: process.env.DB_USER || "postgres",
            password: process.env.DB_PASSWORD || "postgres",
            database: process.env.DB_NAME || "javara_db",
            max: 5,
            connectionTimeoutMillis: 10000,
        }
);

async function initializeDatabase() {
    const schemaPath = path.join(__dirname, "schema.sql");

    if (!fs.existsSync(schemaPath)) {
        throw new Error("File schema.sql tidak ditemukan.");
    }

    const schema = fs.readFileSync(schemaPath, "utf8");

    const client = await pool.connect();

    try {
        await client.query("BEGIN");
        await client.query(schema);
        await client.query("COMMIT");

        console.log(
            "Database schema JAVARA berhasil dibuat atau sudah tersedia."
        );
    } catch (error) {
        await client.query("ROLLBACK");
        throw error;
    } finally {
        client.release();
    }
}

initializeDatabase()
    .catch((error) => {
        console.error(
            "Database schema gagal dibuat:",
            error.code || error.message
        );
        process.exitCode = 1;
    })
    .finally(async () => {
        await pool.end();
    });
