/** Shared Python presentation metadata; never engineering calculations. */
export interface PumpTypeEntry {
  code: string;
  family: string;
  family_label: string;
  description: string;
  distinctions: string[];
  generic: boolean;
  generic_note: string;
  alt: string;
  locations: Array<{ key: string; label: string }>;
  construction_svg: string | null;
  measurement_svg: string | null;
  presentation_notes?: string[];
  construction_variants?: Array<{ code: string; label: string; svg: string }>;
}
export interface PumpTypeCatalog {
  language: "en" | "pt";
  entries: PumpTypeEntry[];
  labels: Record<string, string>;
}
