import { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "com.noir.app",
  appName: "N.O.I.R.",
  webDir: "../desktop/dist",
  server: {
    androidScheme: "https",
    cleartext: true,
  },
  android: {
    allowMixedContent: true,
    backgroundColor: "#06090F",
  },
};

export default config;
