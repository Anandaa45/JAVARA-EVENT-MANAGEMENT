const fs = require("fs");
const path = require("path");
const { Pool } = require("pg");
require("dotenv").config({ override: true });

const pool = new Pool({
    host: process.env.DB_HOST || "localhost",
    port: Number(process.env.DB_PORT) || 5432,
    user: process.env.DB_USER || "postgres",
    password: process.env.DB_PASSWORD || undefined,
    database: process.env.DB_NAME || "javara_db",
});

async function initializeDatabase() {
    const schema = fs.readFileSync(path.join(__dirname, "schema.sql"), "utf8");
    await pool.query(schema);
    console.log("Database schema JAVARA berhasil dibuat atau sudah tersedia.");
}

initializeDatabase()
    .catch((error) => {
        console.error(`Database schema gagal dibuat: ${error.code || error.message}`);
        process.exitCode = 1;
    })
    .finally(() => pool.end());
