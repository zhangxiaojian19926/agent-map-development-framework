// Headless decompilation export. No GUI plugin, cursor or selection dependency.
// Writes every function's decompiled C to the file given as the first script argument and
// prints one bounded summary line, so stdout stays far below the runner's output limit.
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;

public class ExportDecompiledC extends GhidraScript {

    private static final int DECOMPILE_TIMEOUT_SECONDS = 60;

    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1 || args[0] == null || args[0].isEmpty()) {
            println("EXPORT_DECOMPILE_FAILED: missing output path argument");
            return;
        }
        File out = new File(args[0]);
        File parent = out.getParentFile();
        if (parent != null && !parent.isDirectory() && !parent.mkdirs()) {
            println("EXPORT_DECOMPILE_FAILED: cannot create " + parent.getAbsolutePath());
            return;
        }
        DecompInterface decompiler = new DecompInterface();
        if (!decompiler.openProgram(currentProgram)) {
            println("EXPORT_DECOMPILE_FAILED: decompiler did not open the program");
            decompiler.dispose();
            return;
        }
        int total = 0;
        int written = 0;
        int failed = 0;
        long bytes = 0;
        try (BufferedWriter writer = new BufferedWriter(new FileWriter(out))) {
            writer.write("/* program: " + currentProgram.getName() + " */\n");
            writer.write("/* language: " + currentProgram.getLanguageID() + " */\n\n");
            FunctionIterator functions = currentProgram.getFunctionManager().getFunctions(true);
            while (functions.hasNext() && !monitor.isCancelled()) {
                Function function = functions.next();
                total++;
                DecompileResults results = decompiler.decompileFunction(
                    function, DECOMPILE_TIMEOUT_SECONDS, monitor);
                if (results == null || !results.decompileCompleted()
                        || results.getDecompiledFunction() == null) {
                    failed++;
                    continue;
                }
                String code = results.getDecompiledFunction().getC();
                if (code == null) {
                    failed++;
                    continue;
                }
                writer.write("/* function: " + function.getName()
                    + " @ " + function.getEntryPoint() + " */\n");
                writer.write(code);
                writer.write("\n\n");
                written++;
                bytes += code.length();
            }
        } finally {
            decompiler.dispose();
        }
        println("EXPORT_DECOMPILE_OK functions=" + total + " written=" + written
            + " failed=" + failed + " bytes=" + bytes + " path=" + out.getAbsolutePath());
    }
}
