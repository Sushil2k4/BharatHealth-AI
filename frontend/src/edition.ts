import type { Turn } from "./api";
export const demo = false;
export const scenarios: Record<string, Required<Pick<Turn, "q" | "r">>[]> = {};
export function recorded(_path: string, _init?: RequestInit): unknown {
  throw Error("No examples in local mode");
}

export const liveRequest = recorded;
