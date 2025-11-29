import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}



// In shadcn/ui and related projects, cn is typically a helper function that combines clsx and tailwind-merge.