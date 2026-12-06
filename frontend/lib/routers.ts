import type { Policy } from "@/lib/types";

// Router names shown in the interface.
export const ROUTERS: { value: Policy["routing_policy"]; label: string }[] = [
  { value: "rules", label: "Rules" },
  { value: "frozen", label: "Router v1" },
  { value: "bandit", label: "ε-greedy" },
  { value: "linucb", label: "LinUCB" },
  { value: "calibrated", label: "Router v2 (IRT)" },
  { value: "calibrated_ucb", label: "Router v2 + UCB" },
  { value: "llm", label: "LLM router" },
];

export function routerLabel(policy?: string | null): string {
  return ROUTERS.find((r) => r.value === policy)?.label ?? policy ?? "";
}
