import "./globals.css";
export const metadata = { title: "Bitcoin Treasury Intelligence", description: "Evidence-backed corporate Bitcoin treasury research." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
