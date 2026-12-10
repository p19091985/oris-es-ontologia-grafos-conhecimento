import java.awt.Color;
import java.awt.Font;
import java.awt.font.FontRenderContext;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import com.google.gson.GsonBuilder;
import org.gephi.graph.api.*;
import org.gephi.io.importer.api.*;
import org.gephi.io.exporter.api.ExportController;
import org.gephi.io.exporter.preview.SVGExporter;
import org.gephi.layout.plugin.forceAtlas2.*;
import org.gephi.preview.api.*;
import org.gephi.preview.types.EdgeColor;
import org.gephi.preview.types.DependantColor;
import org.gephi.project.api.*;
import org.gephi.statistics.plugin.ConnectedComponents;
import org.openide.util.Lookup;

/** Importação, disposição visual, persistência e inspeção pelo Gephi Toolkit. */
public class OrisGephi {
    static final ProjectController PC = Lookup.getDefault().lookup(ProjectController.class);
    static GraphModel graph() {
        return Lookup.getDefault().lookup(GraphController.class).getGraphModel();
    }
    static void writeJson(Path file, Object value) throws Exception {
        Files.writeString(file, new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create().toJson(value) + "\n");
    }
    static Map<String,Object> attrs(Element e) {
        Map<String,Object> a = new TreeMap<>();
        for (Column c : e.getAttributeColumns()) {
            Object v = e.getAttribute(c);
            // O Gephi normaliza o ID interno da coluna para minúsculas;
            // o título conserva o nome qualificado original da propriedade.
            if (v != null) a.put(c.getTitle(), v);
        }
        return a;
    }
    static void snapshot(Path file) throws Exception {
        GraphModel gm = graph();
        List<Object> nodes = new ArrayList<>(), edges = new ArrayList<>();
        for (Node n : gm.getGraph().getNodes().toArray()) {
            nodes.add(Map.of("id", n.getId(), "label", n.getLabel(), "atributos", attrs(n),
                             "x", n.x(), "y", n.y(), "tamanho", n.size(), "cor", n.getColor().getRGB()));
        }
        for (Edge e : gm.getGraph().getEdges().toArray()) {
            edges.add(Map.of("id", e.getId(), "origem", e.getSource().getId(), "destino", e.getTarget().getId(),
                             "dirigida", e.isDirected(), "kind", gm.getEdgeTypeLabel(e.getType()), "atributos", attrs(e)));
        }
        writeJson(file, Map.of("nos", nodes, "arestas", edges, "dirigido", gm.isDirected(), "multigrafo", gm.isMultiGraph()));
    }
    static void importar(Path input, Path log) throws Exception {
        ImportController ic = Lookup.getDefault().lookup(ImportController.class);
        Container c = ic.importFile(input.toFile());
        c.getLoader().setEdgeDefault(EdgeDirectionDefault.DIRECTED);
        c.getLoader().setAllowParallelEdge(true);
        c.getLoader().setAutoScale(false);
        Workspace w = ic.process(c);
        PC.openWorkspace(w);
        Files.writeString(log, c.getReport().getText(true));
        if (!c.getReport().getIssuesList(Issue.Level.SEVERE.toInteger()).isEmpty()) {
            throw new IllegalStateException("Importação com erro; consulte " + log);
        }
    }
    static void preparar(Path out, Path evidencias) throws Exception {
        GraphModel gm = graph();
        DirectedGraph g = gm.getDirectedGraph();
        gm.getNodeTable().addColumn("grau_entrada", Integer.class);
        gm.getNodeTable().addColumn("grau_saida", Integer.class);
        for (Node n : g.getNodes().toArray()) {
            n.setAttribute("grau_entrada", g.getInDegree(n));
            n.setAttribute("grau_saida", g.getOutDegree(n));
            n.setSize(7f + (float)Math.sqrt(g.getDegree(n)) * 2f);
        }
        ConnectedComponents cc = new ConnectedComponents();
        cc.setDirected(true);
        cc.execute(gm);
        writeJson(evidencias.resolve("estatisticas.json"), Map.of("nos", g.getNodeCount(), "arestas", g.getEdgeCount(),
            "componentes_fracamente_conexos", cc.getConnectedComponentsCount(), "tamanhos_componentes", cc.getComponentsSize(),
            "aviso", "Graus contam propriedades paralelas e relações materializadas; não são indicadores de efetividade social."));
        ForceAtlas2 layout = new ForceAtlas2(new ForceAtlas2Builder());
        layout.setGraphModel(gm);
        layout.resetPropertiesValues();
        layout.setThreadsCount(1);
        layout.setInitialisationSeed(42);
        layout.setScalingRatio(70.0);
        layout.setGravity(0.5);
        layout.setBarnesHutOptimize(false);
        layout.setAdjustSizes(true);
        layout.initAlgo();
        for (int i = 0; i < 1500 && layout.canAlgo(); i++) layout.goAlgo();
        layout.endAlgo();
        // Amplia a separação visual; não altera relações ou atributos do domínio.
        for (Node n : g.getNodes().toArray()) {
            n.setPosition(n.x()*1.6f, n.y()*1.6f);
            if (!Float.isFinite(n.x()) || !Float.isFinite(n.y())) throw new IllegalStateException("Coordenada inválida");
        }
        Font fonte = new Font("SansSerif", Font.PLAIN, 14);
        FontRenderContext frc = new FontRenderContext(null, true, true);
        Node[] lista = g.getNodes().toArray();
        // Afasta caixas de rótulos sobrepostos após o layout; sem ocultar indivíduos.
        for (int passo = 0; passo < 1000; passo++) {
            boolean mudou = false;
            for (int i=0; i<lista.length; i++) for (int j=i+1; j<lista.length; j++) {
                Node a = lista[i], b = lista[j];
                double largura = (fonte.getStringBounds(a.getLabel(), frc).getWidth()
                                  + fonte.getStringBounds(b.getLabel(), frc).getWidth()) / 2 + 12;
                if (Math.abs(a.x()-b.x()) < largura && Math.abs(a.y()-b.y()) < 30) {
                    float delta = (30 - Math.abs(a.y()-b.y())) / 2 + 1;
                    if (a.y() < b.y()) delta = -delta;
                    a.setY(a.y()+delta); b.setY(b.y()-delta); mudou = true;
                }
            }
            if (!mudou) break;
        }
        PreviewController pv = Lookup.getDefault().lookup(PreviewController.class);
        PreviewProperties props = pv.getModel().getProperties();
        props.putValue(PreviewProperty.SHOW_NODE_LABELS, true);
        props.putValue(PreviewProperty.NODE_LABEL_FONT, fonte);
        props.putValue(PreviewProperty.NODE_LABEL_AVOID_OVERLAP, false);
        props.putValue(PreviewProperty.NODE_LABEL_PROPORTIONAL_SIZE, false);
        props.putValue(PreviewProperty.NODE_LABEL_SHOW_BOX, true);
        props.putValue(PreviewProperty.NODE_LABEL_BOX_COLOR, new DependantColor(Color.WHITE));
        props.putValue(PreviewProperty.NODE_LABEL_BOX_OPACITY, 85f);
        props.putValue(PreviewProperty.EDGE_COLOR, new EdgeColor(new Color(120, 136, 153)));
        props.putValue(PreviewProperty.EDGE_THICKNESS, 0.7f);
        props.putValue(PreviewProperty.EDGE_OPACITY, 55f);
        props.putValue(PreviewProperty.EDGE_CURVED, true);
        props.putValue(PreviewProperty.SHOW_EDGE_LABELS, false);
        props.putValue(PreviewProperty.BACKGROUND_COLOR, Color.WHITE);
        props.putValue(PreviewProperty.MARGIN, 30);
        pv.refreshPreview();
        ExportController ec = Lookup.getDefault().lookup(ExportController.class);
        ec.exportFile(out.resolve("oris-es-layout.gexf").toFile());
        SVGExporter svg = (SVGExporter) ec.getExporter("svg");
        svg.setWorkspace(PC.getCurrentWorkspace());
        svg.setMargin(120f);
        ec.exportFile(out.resolve("oris-es.svg").toFile(), svg);
        PC.renameProject(PC.getCurrentProject(), "ORIS-ES — exemplos fictícios");
        PC.renameWorkspace(PC.getCurrentWorkspace(), "40 indivíduos · 68 relações · ForceAtlas2");
        PC.saveProject(PC.getCurrentProject(), out.resolve("oris-es.gephi").toFile());
        snapshot(evidencias.resolve("importacao.json"));
    }
    public static void main(String[] args) throws Exception {
        // gerar entrada.gexf pasta evidencias | inspecionar arquivo.gephi/ou.gexf snapshot.json
        Path input = Path.of(args[1]).toAbsolutePath(), out = Path.of(args[2]).toAbsolutePath();
        if (args[0].equals("gerar")) {
            Files.createDirectories(out);
            Path evidencias = Path.of(args[3]);
            Files.createDirectories(evidencias);
            importar(input, evidencias.resolve("importacao.log"));
            preparar(out, evidencias);
        } else if (args[0].equals("inspecionar")) {
            if (input.toString().endsWith(".gephi")) PC.openProject(input.toFile());
            else importar(input, Path.of(out + ".log"));
            snapshot(out);
        } else throw new IllegalArgumentException("Modo desconhecido");
        PC.closeCurrentProject();
        System.exit(0); // Encerra threads auxiliares de serviços do Toolkit.
    }
}
