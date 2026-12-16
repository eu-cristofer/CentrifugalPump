import type {
  ApiFns,
  BundledExample,
  CatalogEntry,
  CatalogueFile,
  LoadCatalogueResult,
  EvaluateResult,
  ExportFormat,
  ExportResult,
  FnName,
  MrtColumn,
  MrtOptions,
  MrtRow,
  PasteResult,
  Progress,
  PumpflowDoc,
  Settings,
  WaterProperties,
  WorkerOut,
} from "./types";

/** The part of `Worker` the client needs (so tests can pass a fake). */
export interface WorkerLike {
  postMessage(message: unknown): void;
  onmessage: ((event: MessageEvent) => void) | null;
  onerror: ((event: ErrorEvent) => void) | null;
  terminate(): void;
}

interface Pending {
  resolve: (value: never) => void;
  reject: (reason: Error) => void;
}

/** Typed promise wrapper around the engine worker. */
export class Engine {
  /** Resolves with the Pyodide version once the engine is booted. */
  readonly ready: Promise<string>;
  private nextId = 1;
  private pending = new Map<number, Pending>();
  private resolveReady!: (version: string) => void;
  private rejectReady!: (reason: Error) => void;

  constructor(
    private readonly worker: WorkerLike,
    private readonly onProgress?: (progress: Progress) => void,
  ) {
    this.ready = new Promise<string>((resolve, reject) => {
      this.resolveReady = resolve;
      this.rejectReady = reject;
    });
    this.ready.catch(() => undefined);
    worker.onmessage = (event) => this.handle(event.data as WorkerOut);
    worker.onerror = (event) => this.fail(new Error(event.message || "worker error"));
  }

  private handle(msg: WorkerOut): void {
    if ("type" in msg) {
      if (msg.type === "progress") this.onProgress?.(msg);
      else if (msg.type === "ready") this.resolveReady(msg.version);
      else this.fail(new Error(msg.error));
      return;
    }
    const entry = this.pending.get(msg.id);
    if (!entry) return;
    this.pending.delete(msg.id);
    if (msg.ok) entry.resolve(msg.result as never);
    else entry.reject(new Error(msg.error));
  }

  private fail(error: Error): void {
    this.rejectReady(error);
    for (const entry of this.pending.values()) entry.reject(error);
    this.pending.clear();
  }

  call<F extends FnName>(fn: F, ...args: ApiFns[F]["args"]): Promise<ApiFns[F]["result"]> {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve: resolve as Pending["resolve"], reject });
      this.worker.postMessage({ id, fn, args });
    });
  }

  catalog(): Promise<CatalogEntry[]> {
    return this.call("catalog");
  }

  /** `sep`: the viewer's decimal separator for the status and view texts. */
  evaluate(doc: PumpflowDoc, sep?: "." | ","): Promise<EvaluateResult> {
    return sep ? this.call("evaluate", doc, sep) : this.call("evaluate", doc);
  }

  defaultSettings(kind: string): Promise<Record<string, unknown>> {
    return this.call("default_settings", kind);
  }

  exportReport(
    doc: PumpflowDoc,
    fmt: ExportFormat,
    lang: string | null = null,
  ): Promise<ExportResult> {
    return this.call("export_report", doc, fmt, lang);
  }

  /** Replace the curve files Pump Selection searches (kept in the worker's memory only). */
  loadCatalogue(files: CatalogueFile[]): Promise<LoadCatalogueResult> {
    return this.call("load_catalogue", files);
  }

  decodeSettings(kind: string, encoded: Settings): Promise<Settings> {
    return this.call("decode_settings", kind, encoded);
  }

  encodeSettings(kind: string, runtime: Settings): Promise<Settings> {
    return this.call("encode_settings", kind, runtime);
  }

  unitOptions(dimension: string): Promise<Array<[string, string]>> {
    return this.call("unit_options", dimension);
  }

  convert(
    value: number,
    from: string,
    to: string,
    dimension: string,
    densRel: number | null = null,
  ): Promise<number | null> {
    return this.call("convert", value, from, to, dimension, densRel);
  }

  explain(key: string): Promise<string> {
    return this.call("explain", key);
  }

  standards(): Promise<Array<[string, string]>> {
    return this.call("standards");
  }

  clients(): Promise<Array<[string, string]>> {
    return this.call("clients");
  }

  standardLabel(key: string, client: string | null = null): Promise<string> {
    return this.call("standard_label", key, client);
  }

  waterDensity(tempC: number): Promise<number> {
    return this.call("water_density", tempC);
  }

  waterProperties(tempC: number): Promise<WaterProperties> {
    return this.call("water_properties", tempC);
  }

  pumpTypes(): Promise<Array<[string, string]>> {
    return this.call("pump_types");
  }

  pumpTypeHint(code: string): Promise<string> {
    return this.call("pump_type_hint", code);
  }

  pumpTypeCatalog(lang: string): Promise<import("./pumpTypes").PumpTypeCatalog> {
    return this.call("pump_type_catalog", lang);
  }

  atmosphere(unit: string): Promise<number> {
    return this.call("atmosphere", unit);
  }

  parsePaste(
    text: string,
    columns: Record<string, string>,
    pressureRef: string,
  ): Promise<PasteResult> {
    return this.call("parse_paste", text, columns, pressureRef);
  }

  nextTime(rows: Array<{ time?: string }>): Promise<string> {
    return this.call("next_time", rows);
  }

  mrtOptions(): Promise<MrtOptions> {
    return this.call("mrt_options");
  }

  parseMrtPaste(text: string, columns: MrtColumn[]): Promise<MrtRow[]> {
    return this.call("parse_mrt_paste", text, columns);
  }

  mrtStandardChannels(
    settings: Record<string, unknown>,
    pumpType: string | null,
  ): Promise<MrtColumn[]> {
    return this.call("mrt_standard_channels", settings, pumpType);
  }

  /** The bundled example projects (titles, descriptions and documents). */
  examples(): Promise<BundledExample[]> {
    return this.call("examples");
  }

  /** The desktop's "Demo pipeline": fresh nodes of the single-pump witness chain. */
  demoPipeline(): Promise<PumpflowDoc> {
    return this.call("demo_pipeline");
  }

  dispose(): void {
    this.fail(new Error("engine disposed"));
    this.worker.terminate();
  }
}
