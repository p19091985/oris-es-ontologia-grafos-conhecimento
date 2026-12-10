package oris.teste;

import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.osgi.framework.*;
import org.protege.editor.core.ProtegeManager;
import org.protege.editor.core.editorkit.EditorKit;
import org.protege.editor.core.plugin.PluginUtilities;
import org.protege.editor.owl.OWLEditorKit;
import org.protege.editor.owl.rdf.repository.BasicSparqlReasoner;
import org.protege.editor.owl.rdf.SparqlResultSet;
import org.semanticweb.owlapi.model.*;

/** Teste de integração no processo OSGi do Protégé, sem automatizar cliques. */
public class ProtegeConsultaTest implements BundleActivator {
    static String q(String s) {
        return "\""+s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")+"\"";
    }
    static String valor(Object v) {
        if (v instanceof OWLLiteral) return ((OWLLiteral)v).getLiteral();
        if (v instanceof OWLEntity) return ((OWLEntity)v).getIRI().toString();
        try { return String.valueOf(v.getClass().getMethod("stringValue").invoke(v)); }
        catch (Exception ignored) { return v.toString(); }
    }
    public void start(BundleContext ctx) {
        new Thread(() -> {
            Path out = Paths.get(System.getProperty("oris.resultado"));
            try {
                OWLEditorKit kit = null;
                for (int i=0;i<120 && kit==null;i++) {
                    Thread.sleep(1000);
                    PluginUtilities plugins = PluginUtilities.getInstance();
                    if (plugins.getApplicationContext() == null || plugins.getExtensionRegistry() == null) continue;
                    for (EditorKit k : ProtegeManager.getInstance().getEditorKitManager().getEditorKits()) {
                        if (k instanceof OWLEditorKit) {
                            OWLEditorKit owl = (OWLEditorKit)k;
                            if (owl.getOWLModelManager().getActiveOntology().getOntologyID().toString().contains("https://example.org/oris-es/demonstracao")) kit=owl;
                        }
                    }
                }
                if (kit==null) throw new IllegalStateException("Demonstração não foi aberta no Protégé");
                OWLOntologyManager m = kit.getOWLModelManager().getOWLOntologyManager();
                List<String> imports = new ArrayList<>();
                for (OWLOntology o : m.getOntologies()) imports.add(q(o.getOntologyID().toString()));
                Collections.sort(imports);
                BasicSparqlReasoner r = new BasicSparqlReasoner(m);
                r.precalculate();
                List<String> consultas = new ArrayList<>();
                Path pasta=Paths.get(System.getProperty("oris.consultas"));
                for(int n=1;n<=5;n++) {
                    String nome=String.format("CQ%02d",n);
                    SparqlResultSet rs=r.executeQuery(Files.readString(pasta.resolve(nome+".rq"), StandardCharsets.UTF_8));
                    List<String> rows=new ArrayList<>();
                    for(int i=0;i<rs.getRowCount();i++) {
                        List<String> fields=new ArrayList<>();
                        for(int j=0;j<rs.getColumnCount();j++) {
                            Object v=rs.getResult(i,j);
                            if(v!=null) fields.add(q(rs.getColumnName(j))+":"+q(valor(v)));
                        }
                        rows.add("{"+String.join(",",fields)+"}");
                    }
                    consultas.add(q(nome)+":["+String.join(",",rows)+"]");
                }
                r.dispose();
                List<String> bundles = new ArrayList<>();
                for(Bundle b:ctx.getBundles()) if (b.getSymbolicName().contains("protege") || b.getSymbolicName().contains("sparql") || b.getSymbolicName().contains("rdf")) bundles.add(q(b.getSymbolicName()+" "+b.getVersion()));
                Files.writeString(out,"{\"importacoes\":["+String.join(",",imports)+"],\"bundles\":["+String.join(",",bundles)+"],\"resultados\":{"+String.join(",",consultas)+"}}",StandardCharsets.UTF_8);
                System.exit(0);
            } catch(Throwable ex) {
                ex.printStackTrace();
                try {Files.writeString(out,"{\"erro\":"+q(ex.toString())+"}");}catch(Exception ignored){}
                System.exit(1);
            }
        },"oris-integracao").start();
    }
    public void stop(BundleContext ctx) {}
}
