import "./style.css";
import type { ReactNode } from "react";

export const metadata = { title: "EvalX", description: "Benchmark. Compare. Optimize." };

export default function Layout({ children }: { children: ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
