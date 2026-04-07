import { NextResponse } from "next/server";
import path from "path";
import { spawn } from "child_process";

function runPythonCommand(
  command: string,
  args: string[],
  cwd: string
): Promise<{ stdout: string; stderr: string }> {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, {
      cwd,
      shell: true,
      env: process.env,
    });

    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (data) => {
      stdout += data.toString();
    });

    child.stderr.on("data", (data) => {
      stderr += data.toString();
    });

    child.on("close", (code) => {
      if (code === 0) {
        resolve({ stdout, stderr });
      } else {
        reject(
          new Error(
            stderr || stdout || `Process exited with code ${code ?? "unknown"}`
          )
        );
      }
    });
  });
}

export async function POST(req: Request) {
  try {
    const body = await req.json();

    const season = String(body.season ?? "2025");
    const round = String(body.round ?? "1");
    const driver = String(body.driver ?? "norris");

    const mcN = String(body.mcN ?? "20000");
    const mcSeed = String(body.mcSeed ?? "42");
    const alpha = String(body.alpha ?? "0.35");
    const scProb = String(body.scProb ?? "0.12");
    const scDuration = String(body.scDuration ?? "6");
    const scPenalty = String(body.scPenalty ?? "3.0");

    const projectRoot = path.resolve(process.cwd(), "..", "..");
    const runCaseScript = path.join(projectRoot, "src", "app", "run_case.py");
    const exportScript = path.join(projectRoot, "scripts", "export_runs_to_frontend.py");

    const pythonExe = process.platform === "win32"
      ? path.join(projectRoot, ".venv", "Scripts", "python.exe")
      : path.join(projectRoot, ".venv", "bin", "python");

    const runResult = await runPythonCommand(
      pythonExe,
      [
        runCaseScript,
        "--season",
        season,
        "--round",
        round,
        "--driver",
        driver,
        "--mc-n",
        mcN,
        "--mc-seed",
        mcSeed,
        "--alpha",
        alpha,
        "--sc-prob",
        scProb,
        "--sc-duration",
        scDuration,
        "--sc-penalty",
        scPenalty,
      ],
      projectRoot
    );

    const exportResult = await runPythonCommand(
      pythonExe,
      [exportScript],
      projectRoot
    );

    return NextResponse.json({
      ok: true,
      message: "ARES run completed successfully.",
      run_stdout: runResult.stdout,
      run_stderr: runResult.stderr,
      export_stdout: exportResult.stdout,
      export_stderr: exportResult.stderr,
    });
  } catch (error) {
    return NextResponse.json(
      {
        ok: false,
        message: error instanceof Error ? error.message : "Unknown error",
      },
      { status: 500 }
    );
  }
}