/**
 * Runtime configuration, resolved from environment with safe demo defaults.
 */
import 'dotenv/config';

const bool = (v, d) => (v === undefined ? d : /^(1|true|yes)$/i.test(v));

export const config = {
  port: Number(process.env.PORT || 5000),
  jwtSecret: process.env.JWT_SECRET || 'civiceye-demo-secret-change-in-production',
  jwtExpiry: process.env.JWT_EXPIRY || '7d',
  bcryptRounds: Number(process.env.BCRYPT_ROUNDS || 10),
  uploadDir: process.env.UPLOAD_DIR || 'uploads',
  maxUploadBytes: Number(process.env.MAX_UPLOAD_MB || 8) * 1024 * 1024,
  corsOrigins: (process.env.CORS_ORIGINS || '*').split(','),
  ai: {
    url: process.env.AI_ENGINE_URL || 'http://127.0.0.1:8000',
    enabled: bool(process.env.AI_ENGINE_ENABLED, true),
    timeoutMs: Number(process.env.AI_TIMEOUT_MS || 8000),
  },
  dedup: {
    maxDistanceM: Number(process.env.DEDUP_RADIUS_M || 80),
    visualThreshold: Number(process.env.DEDUP_VISUAL_TH || 0.65),
    densityRadiusM: Number(process.env.DENSITY_RADIUS_M || 500),
  },
  demo: {
    seedOnBoot: bool(process.env.SEED_ON_BOOT, false),
    slowNetworkMs: Number(process.env.DEMO_LATENCY_MS || 0),
  },
};

export const isProd = process.env.NODE_ENV === 'production';
