import type { NextConfig } from "next";
const config: NextConfig = { output: "standalone", turbopack: { root: process.cwd() }, agentRules: false, experimental: { agentUpgrade: false } };
export default config;
