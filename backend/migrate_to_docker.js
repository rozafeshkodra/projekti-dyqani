const { PrismaClient } = require("@prisma/client");
const fs = require("fs");
const path = require("path");

function readEnv(filePath) {
  const content = fs.readFileSync(filePath, "utf8");
  const env = {};

  content.split(/\r?\n/).forEach((line) => {
    const match = line.match(/^([^#=\s]+)=(.*)$/);

    if (match) {
      let value = match[2].trim();

      if (
        (value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'"))
      ) {
        value = value.slice(1, -1);
      }

      env[match[1]] = value;
    }
  });

  return env;
}

const backendEnv = readEnv(path.join(__dirname, ".env"));
const rootEnv = readEnv(path.join(__dirname, "..", ".env"));

const localUrl = backendEnv.DATABASE_URL;

const dockerUrl =
  `postgresql://${encodeURIComponent(rootEnv.POSTGRES_USER)}:` +
  `${encodeURIComponent(rootEnv.POSTGRES_PASSWORD)}@localhost:5433/` +
  `${encodeURIComponent(rootEnv.POSTGRES_DB)}?schema=public`;

if (
  !localUrl ||
  !rootEnv.POSTGRES_USER ||
  !rootEnv.POSTGRES_PASSWORD ||
  !rootEnv.POSTGRES_DB
) {
  throw new Error("Database configuration is incomplete.");
}

const localDB = new PrismaClient({
  datasources: { db: { url: localUrl } },
});

const dockerDB = new PrismaClient({
  datasources: { db: { url: dockerUrl } },
});

async function migrate() {
  try {
    console.log("Connecting to databases...");

    await localDB.$connect();
    await dockerDB.$connect();

    console.log("Connected successfully!");

    const tables = [
      ["category", "Category"],
      ["supplier", "Supplier"],
      ["product", "Product"],
      ["stockBatch", "StockBatch"],
      ["expiryAlert", "ExpiryAlert"],
      ["user", "User"],
    ];

    const data = {};

    for (const [model, name] of tables) {
      data[model] = await localDB[model].findMany();
      console.log(`${name}: ${data[model].length} records found.`);
    }

    await dockerDB.$transaction(
      async (tx) => {
        for (const [model, name] of tables) {
          if (data[model].length > 0) {
            await tx[model].createMany({
              data: data[model],
              skipDuplicates: true,
            });
          }

          const count = await tx[model].count();

          if (count !== data[model].length) {
            throw new Error(
              `${name}: record count mismatch. Expected ${data[model].length}, found ${count}.`,
            );
          }

          console.log(`${name}: ${count} records in Docker.`);
        }

        for (const [, name] of tables) {
          await tx.$queryRawUnsafe(`
                    SELECT setval(
                        pg_get_serial_sequence('"${name}"', 'id'),
                        COALESCE(MAX(id),1),
                        COUNT(*)>0
                    )
                    FROM "${name}";
                `);
        }
      },
      {
        timeout: 60000,
      },
    );

    console.log("Migration completed successfully!");
  } catch (error) {
    console.error("Migration failed:", error.message);
  } finally {
    await localDB.$disconnect();
    await dockerDB.$disconnect();
  }
}

migrate();
