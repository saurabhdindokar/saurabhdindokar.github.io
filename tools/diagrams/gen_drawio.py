"""Portfolio architecture diagrams as draw.io files (card style: icon + text inside each node).

Usage:  python -I tools/diagrams/gen_drawio.py            (writes assets/diagrams/*.drawio)
Then:   python -I tools/diagrams/export.py                 (SVG + PNG via draw.io desktop)

Icons: official AWS Architecture Icons and Kubernetes icons (draw.io stencils); brand logos from
assets/logos (Simple Icons, CC0, coloured copies). Every node is a white card, so connectors attach
to card edges and never cross text or icons.
"""
import base64, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "assets", "diagrams")
LOGOS = os.path.join(REPO, "assets", "logos")

CARD_W, CARD_H, ICON = 146, 52, 30
C = dict(compute="#ED7100", storage="#7AA116", db="#C925D1", net="#8C4FFF", sec="#DD344C",
         mgmt="#E7157B", integ="#E7157B", dev="#C925D1", gen="#232F3E", k8s="#326CE5", logo="#64748B")
SVC = {"ec2": "compute", "lambda": "compute", "fargate": "compute", "ecs": "compute", "eks": "compute",
       "ecr": "compute", "auto_scaling2": "compute", "s3": "storage", "rds": "db",
       "documentdb_with_mongodb_compatibility": "db", "elasticache": "db", "cloudfront": "net", "route_53": "net",
       "waf": "sec", "secrets_manager": "sec", "identity_and_access_management": "sec",
       "key_management_service": "sec", "certificate_manager_3": "sec", "single_sign_on": "sec",
       "cloudwatch_2": "mgmt", "systems_manager": "mgmt", "cloudtrail": "mgmt", "organizations": "mgmt",
       "control_tower": "mgmt", "eventbridge": "integ", "sqs": "integ", "sns": "integ", "xray": "dev",
       "codebuild": "dev", "codepipeline": "dev"}
RES = {"internet_gateway": "net", "nat_gateway": "net", "endpoints": "net", "flow_logs": "net",
       "application_load_balancer": "net", "hosted_zone": "net", "internet_alt2": "gen", "users": "gen",
       "user": "gen", "client": "gen", "generic_database": "gen", "alarm": "mgmt", "queue": "integ",
       "role": "sec", "permissions": "sec", "policy": "sec", "mfa_token": "sec", "sts": "sec",
       "access_analyzer": "sec", "snapshot": "storage", "instances": "compute", "container_1": "compute",
       "organizations_account": "mgmt", "organizations_organizational_unit": "mgmt"}
BOX = {"": ("#F8FAFC", "#94A3B8"), "ok": ("#ECFDF5", "#059669"), "warn": ("#FFF7ED", "#EA580C"),
       "info": ("#EFF6FF", "#2563EB")}

_logo = {}
def logo_uri(name):
    if name not in _logo:
        svg = open(os.path.join(LOGOS, name + ".svg"), encoding="utf-8").read()
        if "<script" in svg.lower():
            raise SystemExit("logo contains script: " + name)
        _logo[name] = "data:image/svg+xml," + base64.b64encode(svg.encode()).decode()
    return _logo[name]

def icon_style(kind, name):
    if kind == "svc":
        return (f"sketch=0;outlineConnect=0;gradientColor=none;fillColor={C[SVC[name]]};strokeColor=#ffffff;"
                f"dashed=0;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{name};"), C[SVC[name]]
    if kind == "res":
        return (f"sketch=0;outlineConnect=0;gradientColor=none;fillColor={C[RES[name]]};strokeColor=none;"
                f"dashed=0;aspect=fixed;pointerEvents=1;shape=mxgraph.aws4.{name};"), C[RES[name]]
    if kind == "k8s":
        return (f"aspect=fixed;dashed=0;strokeColor=#ffffff;fillColor=#326CE5;points=[];"
                f"shape=mxgraph.kubernetes.icon;prIcon={name};"), C["k8s"]
    if kind == "logo":
        return f"shape=image;aspect=fixed;imageAspect=1;image={logo_uri(name)};", C["logo"]
    raise ValueError(kind)

TXT = "fontFamily=Helvetica;fontSize=12;fontColor=#1E293B;html=0;whiteSpace=wrap;"
GROUP = {
    "cloud":   "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud_alt;strokeColor=#232F3E;fillColor=none;fontColor=#232F3E;",
    "vpc":     "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc;strokeColor=#8C4FFF;fillColor=none;fontColor=#6D28D9;",
    "public":  "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#7AA116;fillColor=#F2F6E8;fontColor=#3F6212;",
    "private": "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;fontColor=#0E6F8A;",
    "asg":     "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_auto_scaling_group;grStroke=1;strokeColor=#ED7100;fillColor=none;fontColor=#B45309;dashed=1;",
    "account": "rounded=0;fillColor=none;strokeColor=#E7157B;fontColor=#BE185D;spacingLeft=10;",
    "k8s":     "rounded=1;arcSize=3;fillColor=#EEF3FD;strokeColor=#326CE5;fontColor=#1D4ED8;spacingLeft=10;",
    "ci":      "rounded=1;arcSize=3;fillColor=#FFF7ED;strokeColor=#EA580C;fontColor=#9A3412;dashed=1;spacingLeft=10;",
    "ops":     "rounded=1;arcSize=3;fillColor=#F8FAFC;strokeColor=#64748B;fontColor=#334155;dashed=1;spacingLeft=10;",
    "green":   "rounded=1;arcSize=3;fillColor=#F0FDF4;strokeColor=#16A34A;fontColor=#166534;dashed=1;spacingLeft=10;",
}
GROUP_COMMON = ("container=1;collapsible=0;recursiveResize=0;pointerEvents=0;html=0;fontFamily=Helvetica;"
                "fontSize=12;fontStyle=1;verticalAlign=top;align=left;spacingTop=4;")
EDGE = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=0;strokeColor=#475569;"
        "strokeWidth=1.5;endArrow=blockThin;endFill=1;endSize=6;fontFamily=Helvetica;fontSize=12;"
        "fontColor=#334155;labelBackgroundColor=#FFFFFF;")
PORT = {  # shorthand connection points
    "r": "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", "l": "exitX=0;exitY=0.5;entryX=1;entryY=0.5;",
    "d": "exitX=0.5;exitY=1;entryX=0.5;entryY=0;", "u": "exitX=0.5;exitY=0;entryX=0.5;entryY=1;",
    "dR": "exitX=0.82;exitY=1;entryX=0.82;entryY=0;", "uR": "exitX=0.82;exitY=0;entryX=0.82;entryY=1;",
}


class D:
    def __init__(self, name, title, X=172, Y=100):
        self.name, self.title, self.X, self.Y = name, title, X, Y
        self.nodes, self.groups, self.edges = {}, [], []

    def n(self, nid, label, kind, sub, col, row, w=CARD_W, h=None):
        lines = label.count("\n") + 1
        h = h or (CARD_H if lines <= 2 else 18 * lines + 14)
        cx, cy = col * self.X, row * self.Y
        self.nodes[nid] = dict(label=label, kind=kind, sub=sub, x=cx - w / 2, y=cy - h / 2, w=w, h=h)
        return self

    def b(self, nid, label, variant, col, row, **k):
        return self.n(nid, label, "box", variant, col, row, **k)

    def g(self, gid, label, kind, members, pad=20):
        self.groups.append(dict(id=gid, label=label, kind=kind, members=members, pad=pad))
        return self

    def e(self, a, b, port="", label="", dashed=False, arrow=True):
        self.edges.append((a, b, PORT.get(port, port), label, dashed, arrow))
        return self

    def xml(self):
        boxes = {k: (v["x"], v["y"], v["x"] + v["w"], v["y"] + v["h"]) for k, v in self.nodes.items()}
        for gr in self.groups:  # inner groups first
            bb = [boxes[m] for m in gr["members"]]
            p = gr["pad"]
            x0, x1 = min(b[0] for b in bb) - p, max(b[2] for b in bb) + p
            icon = GROUP[gr["kind"]].startswith("shape=mxgraph.aws4.group")
            need = len(gr["label"]) * 7.3 + (44 if icon else 22)
            if x1 - x0 < need:
                grow = (need - (x1 - x0)) / 2
                x0, x1 = x0 - grow, x1 + grow
            boxes[gr["id"]] = (x0, min(b[1] for b in bb) - p - 26, x1, max(b[3] for b in bb) + p)
        cells, nodes, edges = [], [], []
        for gr in reversed(self.groups):
            x0, y0, x1, y1 = boxes[gr["id"]]
            st = GROUP[gr["kind"]] + GROUP_COMMON + ("" if "spacingLeft" in GROUP[gr["kind"]] else "spacingLeft=34;")
            cells.append(f'<mxCell id="{gr["id"]}" value="{html.escape(gr["label"])}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" as="geometry"/></mxCell>')
        for nid, nd in self.nodes.items():
            val = html.escape(nd["label"]).replace("\n", "&#xa;")
            if nd["kind"] == "box":
                fill, stroke = BOX[nd["sub"]]
                st = (f"rounded=1;arcSize=12;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;align=center;"
                      f"verticalAlign=middle;spacing=6;" + TXT)
                nodes.append(f'<mxCell id="{nid}" value="{val}" style="{st}" vertex="1" parent="1">'
                             f'<mxGeometry x="{nd["x"]:.0f}" y="{nd["y"]:.0f}" width="{nd["w"]}" height="{nd["h"]}" as="geometry"/></mxCell>')
                continue
            ist, colour = icon_style(nd["kind"], nd["sub"])
            st = (f"rounded=1;arcSize=12;fillColor=#FFFFFF;strokeColor={colour};strokeWidth=1.25;align=left;"
                  f"verticalAlign=middle;spacingLeft={ICON + 16};spacingRight=4;" + TXT)
            nodes.append(f'<mxCell id="{nid}" value="{val}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{nd["x"]:.0f}" y="{nd["y"]:.0f}" width="{nd["w"]}" height="{nd["h"]}" as="geometry"/></mxCell>')
            iy = nd["y"] + (nd["h"] - ICON) / 2
            nodes.append(f'<mxCell id="{nid}_i" value="" style="{ist}connectable=0;" vertex="1" parent="1">'
                         f'<mxGeometry x="{nd["x"] + 9:.0f}" y="{iy:.0f}" width="{ICON}" height="{ICON}" as="geometry"/></mxCell>')
        for i, (a, b, port, label, dashed, arrow) in enumerate(self.edges):
            st = EDGE + port + ("dashed=1;" if dashed else "") + ("" if arrow else "endArrow=none;")
            edges.append(f'<mxCell id="e{i}" value="{html.escape(label)}" style="{st}" edge="1" parent="1" source="{a}" target="{b}">'
                         f'<mxGeometry relative="1" as="geometry"/></mxCell>')
        body = "".join(cells + edges + nodes)
        return (f'<mxfile host="drawio" type="device"><diagram id="{self.name}" name="{html.escape(self.title)}">'
                f'<mxGraphModel grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" '
                f'pageScale="1" background="#FFFFFF" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                f'{body}</root></mxGraphModel></diagram></mxfile>\n')


DIAGRAMS = []
def add(d):
    DIAGRAMS.append(d)
    return d

# ===================== Self-built labs =====================
d = add(D("independent-01-secure-multi-az-vpc", "Secure Multi-AZ VPC Foundation"))
(d.n("inet", "Internet", "res", "internet_alt2", 2.5, 0).n("cw", "CloudWatch Logs\n(bounded retention)", "svc", "cloudwatch_2", 4.4, 0, w=170)
  .n("igw", "Internet Gateway", "res", "internet_gateway", 2.5, 1.3).n("fl", "VPC Flow Logs", "res", "flow_logs", 4.4, 1.3)
  .n("nata", "NAT Gateway\n(optional)", "res", "nat_gateway", 0.6, 2.7).n("natb", "NAT Gateway\n(optional)", "res", "nat_gateway", 4.4, 2.7)
  .n("appa", "App tier", "res", "instances", 0.6, 4.0).n("ssm", "SSM interface\nendpoints", "res", "endpoints", 2.5, 4.0)
  .n("appb", "App tier", "res", "instances", 4.4, 4.0)
  .n("dba", "Data tier", "res", "generic_database", 0.6, 5.3).n("s3ep", "S3 gateway\nendpoint", "res", "endpoints", 2.5, 5.3)
  .n("dbb", "Data tier", "res", "generic_database", 4.4, 5.3).n("s3", "Amazon S3", "svc", "s3", 2.5, 6.7)
  .g("puba", "Public subnet A", "public", ["nata"], 18).g("pubb", "Public subnet B", "public", ["natb"], 18)
  .g("priva", "App subnet A", "private", ["appa"], 18).g("privb", "App subnet B", "private", ["appb"], 18)
  .g("isoa", "Data subnet A", "private", ["dba"], 18).g("isob", "Data subnet B", "private", ["dbb"], 18)
  .g("vpc", "VPC (two Availability Zones)", "vpc", ["puba", "pubb", "priva", "privb", "isoa", "isob", "igw", "fl", "ssm", "s3ep"], 18)
  .e("inet", "igw", "d").e("igw", "nata", "exitX=0;exitY=0.5;entryX=1;entryY=0.5;").e("igw", "natb", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
  .e("appa", "nata", "uR", "egress", True, False).e("appb", "natb", "uR", "egress", True, False)
  .e("appa", "dba", "dR").e("appb", "dbb", "dR").e("appa", "ssm", "r").e("appb", "ssm", "l")
  .e("appa", "s3ep", "exitX=1;exitY=0.85;entryX=0;entryY=0.5;").e("appb", "s3ep", "exitX=0;exitY=0.85;entryX=1;entryY=0.5;")
  .e("s3ep", "s3", "d").e("fl", "cw", "u"))

d = add(D("independent-02-three-tier-aws-platform", "Highly Available Three-Tier AWS Platform"))
(d.n("user", "Users", "res", "users", -0.2, 1.5).n("acm", "ACM certificate", "svc", "certificate_manager_3", 1.15, -1.0)
  .n("alb", "Application Load\nBalancer (HTTPS)", "res", "application_load_balancer", 1.15, 1.5)
  .b("tg", "Target group\n(health checks)", "", 2.3, 1.5)
  .n("ec2a", "EC2 in AZ A", "svc", "ec2", 3.45, 1.0).n("ec2b", "EC2 in AZ B", "svc", "ec2", 3.45, 2.0)
  .n("rds", "Private PostgreSQL\nRDS", "svc", "rds", 4.75, 1.5).n("sm", "Managed RDS secret", "svc", "secrets_manager", 4.75, -1.0)
  .n("cw", "CloudWatch metrics", "svc", "cloudwatch_2", 2.9, 3.9).n("ssm", "Systems Manager\n(no SSH)", "svc", "systems_manager", 4.1, 3.9)
  .g("asg", "Auto Scaling group", "asg", ["ec2a", "ec2b"], 18).g("vpc", "VPC", "vpc", ["alb", "tg", "asg", "rds"], 22)
  .e("user", "alb", "r", "HTTPS").e("acm", "alb", "d").e("alb", "tg", "r").e("tg", "asg", "r").e("asg", "rds", "r", "5432")
  .e("sm", "rds", "d").e("cw", "asg", "exitX=0.5;exitY=0;entryX=0.3;entryY=1;", "scale", True)
  .e("ssm", "asg", "exitX=0.5;exitY=0;entryX=0.7;entryY=1;", "", True))

d = add(D("independent-03-ecs-fargate-platform", "Private ECS Fargate Application Platform"))
(d.n("user", "Users", "res", "users", 0, 1.4).n("alb", "Application\nLoad Balancer", "res", "application_load_balancer", 1.15, 1.4)
  .b("tg", "IP target group", "", 2.3, 1.4).n("ecs", "ECS service", "svc", "ecs", 3.45, 1.4)
  .n("task", "Fargate tasks", "svc", "fargate", 4.6, 1.4).n("ecr", "Amazon ECR\n(scan on push)", "svc", "ecr", 3.45, -0.9)
  .n("exec", "Execution role", "res", "role", 2.3, -0.9).n("trole", "Task role\n(empty by default)", "res", "role", 4.6, -0.9)
  .n("logs", "CloudWatch Logs", "svc", "cloudwatch_2", 5.75, 0.8).n("ins", "Container Insights\nservice metrics", "svc", "cloudwatch_2", 5.75, 2.1)
  .n("scale", "Target tracking\nautoscaling", "svc", "auto_scaling2", 4.6, 3.3)
  .g("priv", "Private", "private", ["ecs", "task"], 22).g("vpc", "VPC", "vpc", ["alb", "tg", "priv"], 22)
  .e("user", "alb", "r").e("alb", "tg", "r").e("tg", "ecs", "r").e("ecs", "task", "r")
  .e("ecr", "ecs", "dR", "image").e("exec", "ecs", "exitX=0.5;exitY=1;entryX=0.55;entryY=0;", "", True)
  .e("trole", "task", "d", "", True).e("task", "logs", "exitX=1;exitY=0.3;entryX=0;entryY=0.5;")
  .e("task", "ins", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;").e("ins", "scale", "exitX=0.5;exitY=1;entryX=1;entryY=0.5;")
  .e("scale", "ecs", "exitX=0;exitY=0.5;entryX=0.5;entryY=1;"))

d = add(D("independent-04-private-eks-platform", "Private Amazon EKS Platform Foundation"))
(d.n("admin", "Approved private\nconnectivity", "res", "client", 0, 0).n("api", "Private EKS API\nendpoint", "res", "endpoints", 1.6, 0)
  .n("kms", "KMS envelope\nencryption", "svc", "key_management_service", 3.2, 0)
  .n("cw", "CloudWatch\ncontrol-plane logs", "svc", "cloudwatch_2", 0, 1.4).n("cp", "EKS control plane", "svc", "eks", 1.6, 1.4)
  .n("addons", "Add-ons: VPC CNI,\nCoreDNS, kube-proxy", "k8s", "ds", 3.3, 1.4, w=196)
  .n("ecr", "Amazon ECR", "svc", "ecr", 0, 3.1).n("ng", "Managed node group", "k8s", "node", 1.6, 3.1)
  .n("ssm", "Systems Manager", "svc", "systems_manager", 3.2, 3.1).n("pods", "System and\napplication pods", "k8s", "pod", 1.6, 4.4)
  .g("mgd", "AWS-managed control plane", "k8s", ["api", "cp"], 20).g("priv", "Private subnets", "private", ["ng", "pods"], 20)
  .e("admin", "api", "r").e("api", "cp", "d").e("kms", "api", "l", "secrets", True).e("addons", "cp", "l")
  .e("cp", "cw", "l", "logs").e("cp", "ng", "dR").e("ng", "pods", "d").e("ecr", "ng", "r", "images").e("ssm", "ng", "l", "", True))

d = add(D("independent-05-serverless-event-platform", "Reliable Serverless Event Platform"))
(d.n("up", "Object upload", "res", "user", 0, 1).n("s3", "S3 bucket\n(versioned, KMS)", "svc", "s3", 1.1, 1)
  .n("eb", "EventBridge rule", "svc", "eventbridge", 2.2, 1).n("q", "Encrypted SQS\nwork queue", "svc", "sqs", 3.3, 1)
  .n("fn", "Python Lambda\nprocessor", "svc", "lambda", 4.4, 1).n("logs", "CloudWatch Logs", "svc", "cloudwatch_2", 5.5, 1)
  .n("xray", "X-Ray tracing", "svc", "xray", 4.4, -0.3).n("dlq", "Dead-letter queue", "res", "queue", 3.3, 2.4)
  .n("alarm", "CloudWatch alarm", "res", "alarm", 4.4, 2.4).n("sns", "Encrypted SNS topic", "svc", "sns", 5.5, 2.4)
  .e("up", "s3", "r").e("s3", "eb", "r").e("eb", "q", "r").e("q", "fn", "r", "batch").e("fn", "logs", "r")
  .e("fn", "xray", "u", "", True).e("q", "dlq", "d", "failed", True).e("dlq", "alarm", "r").e("alarm", "sns", "r"))

d = add(D("independent-06-iam-governance", "IAM Governance and Cross-Account Access"))
(d.n("idp", "IAM Identity Center\nor federated role", "svc", "single_sign_on", 0, 0.3).n("mfa", "MFA and\nexternal ID", "res", "mfa_token", 0, 1.8)
  .n("sts", "STS AssumeRole\n(time-limited)", "res", "sts", 1.25, 1.05).n("aud", "Cross-account\nauditor role", "res", "role", 2.55, 1.05)
  .n("pb", "Permissions boundary", "res", "permissions", 2.55, -0.2).n("view", "ViewOnlyAccess", "res", "policy", 2.55, 2.3)
  .n("aa", "IAM Access Analyzer", "res", "access_analyzer", 4.0, 0.4).b("find", "External access\nfindings", "warn", 5.2, 0.4)
  .n("trail", "CloudTrail\n(role preparation)", "svc", "cloudtrail", 4.0, 1.75).n("cwl", "CloudWatch Logs", "svc", "cloudwatch_2", 5.2, 1.75)
  .g("acct", "Audited member account", "account", ["aud", "pb", "view"], 20)
  .g("gov", "Governance evidence", "ops", ["aa", "find", "trail", "cwl"], 20)
  .e("idp", "sts", "exitX=1;exitY=0.5;entryX=0.5;entryY=0;").e("mfa", "sts", "exitX=1;exitY=0.5;entryX=0.5;entryY=1;", "conditions", True)
  .e("sts", "aud", "r").e("pb", "aud", "d", "limits", True).e("view", "aud", "u", "", True).e("aa", "find", "r").e("trail", "cwl", "r"))

d = add(D("independent-07-landing-zone-blueprint", "AWS Multi-Account Landing Zone Blueprint", X=166))
(d.n("ct", "Control Tower\nlifecycle", "svc", "control_tower", 0, 0).n("org", "Organizations root", "svc", "organizations", 2.5, 0)
  .n("sec", "Security OU", "res", "organizations_organizational_unit", 1.0, 1.3)
  .n("infra", "Infrastructure OU", "res", "organizations_organizational_unit", 2.0, 1.3)
  .n("work", "Workloads OU", "res", "organizations_organizational_unit", 3.0, 1.3)
  .n("sand", "Sandbox OU", "res", "organizations_organizational_unit", 4.0, 1.3)
  .n("scp", "Approved-region SCP", "res", "permissions", 5.9, 1.3)
  .n("idc", "IAM Identity Center", "svc", "single_sign_on", 0, 2.6).n("acc", "Member accounts", "res", "organizations_account", 2.5, 2.6)
  .n("kms", "AWS KMS", "svc", "key_management_service", 1.2, 4.0).n("trail", "Organization\nCloudTrail", "svc", "cloudtrail", 2.5, 4.0)
  .n("s3", "Central versioned\nS3 log archive", "svc", "s3", 3.8, 4.0)
  .g("orgg", "AWS Organization", "cloud", ["org", "sec", "infra", "work", "sand", "acc"], 22)
  .e("ct", "org", "r").e("org", "sec", "d").e("org", "infra", "d").e("org", "work", "d").e("org", "sand", "d")
  .e("scp", "sand", "l", "limits regions", True).e("idc", "acc", "r", "sign-in").e("acc", "trail", "d")
  .e("trail", "kms", "l", "encrypt").e("trail", "s3", "r"))

# ===================== Personal product =====================
d = add(D("farmer-buddy-architecture", "Farmer Buddy Architecture"))
(d.n("u", "Visitor, farmer\nor admin", "res", "users", 0, 1).n("ui", "Responsive\nweb interface", "res", "client", 1.1, 1)
  .n("wf", "ASP.NET Web Forms", "logo", "dotnet", 2.2, 1).b("cs", "C# application logic", "info", 3.3, 1)
  .n("sql", "SQL Server", "logo", "microsoftsqlserver", 4.6, 0.3).n("wx", "Weather service", "res", "internet_alt2", 4.6, 1.7)
  .b("portal", "Role-based portal", "ok", 2.2, 2.3).b("kl", "Knowledge and\nlearning", "", 1.1, 3.5)
  .b("fs", "Farmer support", "", 2.2, 3.5).b("ca", "Content\nadministration", "", 3.3, 3.5)
  .g("iis", "IIS Express", "green", ["wf", "cs", "portal", "kl", "fs", "ca"], 20)
  .e("u", "ui", "r").e("ui", "wf", "r").e("wf", "cs", "r").e("cs", "sql", "exitX=1;exitY=0.3;entryX=0;entryY=0.5;")
  .e("cs", "wx", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;", "API").e("wf", "portal", "d")
  .e("portal", "kl", "d").e("portal", "fs", "d").e("portal", "ca", "d"))

# ===================== Professional work =====================
d = add(D("project-01-smart-building-eks-migration", "On-Prem to AWS EKS Migration", X=166))
(d.n("users", "Users", "res", "users", 0, 1.4).n("r53", "Route 53", "svc", "route_53", 1.05, 1.4)
  .n("igw", "Internet Gateway", "res", "internet_gateway", 2.15, 0.3)
  .n("alb", "Application\nLoad Balancer", "res", "application_load_balancer", 2.15, 1.4)
  .n("nat", "NAT Gateway", "res", "nat_gateway", 2.15, 2.5)
  .n("ing", "AWS Load Balancer\nController", "k8s", "ing", 3.3, 1.4).n("eks", "Amazon EKS cluster", "svc", "eks", 4.45, 1.4)
  .n("pods", "Scala, Node.js, Java\nand Angular pods", "k8s", "pod", 4.45, 2.6)
  .b("probe", "Liveness and\nreadiness probes", "ok", 3.3, 2.6).n("data", "Private data layer", "svc", "rds", 5.6, 2.6)
  .n("sg", "Security groups", "res", "permissions", 5.6, 0.3).n("cw", "CloudWatch logs\nand metrics", "svc", "cloudwatch_2", 5.6, -1.2)
  .n("iam", "IAM roles\nand policies", "svc", "identity_and_access_management", 1.15, 3.75)
  .n("git", "Git commit", "logo", "git", 0, 5.0).n("jen", "Jenkins CI pipeline", "logo", "jenkins", 1.15, 5.0)
  .n("ecr", "Amazon ECR", "svc", "ecr", 2.3, 5.0).n("argo", "Argo CD\nGitOps sync", "logo", "argo", 3.45, 5.0)
  .g("pub", "Public subnets", "public", ["igw", "alb", "nat"], 18)
  .g("priv", "Private subnets", "private", ["ing", "eks", "pods", "probe", "data"], 20)
  .g("vpc", "VPC", "vpc", ["pub", "priv", "sg"], 18).g("ci", "CI/CD and GitOps", "ci", ["git", "jen", "ecr", "argo"], 20)
  .e("users", "r53", "r").e("r53", "alb", "r").e("alb", "ing", "r").e("ing", "eks", "r").e("eks", "pods", "d")
  .e("probe", "pods", "r", "", True).e("pods", "data", "r").e("eks", "cw", "exitX=0.5;exitY=0;entryX=0;entryY=0.5;")
  .e("git", "jen", "r").e("jen", "ecr", "r", "push").e("ecr", "argo", "r")
  .e("argo", "pods", "exitX=1;exitY=0.5;entryX=0.5;entryY=1;", "sync").e("iam", "jen", "d", "", True))

d = add(D("project-02-smart-building-cicd-modernization", "CI/CD Modernization and Release Control", X=170))
(d.n("repo", "Git repository", "logo", "git", 0, 0).b("trig", "Pull request or\nrelease tag", "info", 1.1, 0)
  .n("jen", "Jenkins pipeline", "logo", "jenkins", 2.2, 0).n("test", "Build and test", "svc", "codebuild", 3.3, 0)
  .n("img", "Docker build\nand tag", "logo", "docker", 4.4, 0).n("ecr", "Amazon ECR", "svc", "ecr", 5.5, 0)
  .n("art", "S3 build artifacts", "svc", "s3", 2.2, 1.7).n("iam", "IAM roles", "svc", "identity_and_access_management", 3.3, 1.7)
  .b("appr", "Release approval", "warn", 4.4, 1.45).n("dep", "Deployment stage", "svc", "codepipeline", 5.5, 1.7)
  .b("rb", "Rollback runbook", "warn", 4.4, 4.4).n("rt", "EKS or ECS runtime", "svc", "eks", 4.4, 3.2)
  .n("cw", "CloudWatch Logs", "svc", "cloudwatch_2", 5.5, 3.2)
  .e("repo", "trig", "r").e("trig", "jen", "r").e("jen", "test", "r").e("test", "img", "r").e("img", "ecr", "r", "push")
  .e("ecr", "dep", "d").e("jen", "art", "d", "artifacts").e("iam", "art", "l", "", True)
  .e("iam", "jen", "exitX=0.25;exitY=0;entryX=0.8;entryY=1;", "", True)
  .e("iam", "ecr", "exitX=0.75;exitY=0;entryX=0.2;entryY=1;", "", True)
  .e("appr", "dep", "exitX=1;exitY=0.5;entryX=0;entryY=0.2;", "gate", True).e("dep", "rt", "exitX=0;exitY=0.95;entryX=0.5;entryY=0;")
  .e("dep", "cw", "d")
  .e("rb", "dep", "exitX=1;exitY=0.5;entryX=1;entryY=0.8;", "rollback", True))

d = add(D("project-03-smart-building-monitoring-backup", "Monitoring, Backup and Cost Optimization", X=168))
(d.n("apps", "Application workloads", "res", "container_1", 1.0, 0).n("logs", "CloudWatch Logs", "svc", "cloudwatch_2", 0.4, 1.2)
  .n("met", "CloudWatch metrics", "svc", "cloudwatch_2", 1.6, 1.2).b("ret", "Retention policy", "", 0.4, 2.4)
  .n("alarm", "Alarms and\nnotifications", "res", "alarm", 1.6, 2.4).b("cost", "Cost review", "ok", 0.4, 3.6)
  .b("inc", "Incident runbooks", "warn", 1.6, 3.6).n("s3", "S3 lifecycle", "svc", "s3", -0.8, 3.6)
  .n("jen", "Jenkins server", "logo", "jenkins", 3.4, 0).n("ebs", "EBS snapshot plan", "res", "snapshot", 4.6, 0)
  .n("pv", "Kubernetes\npersistent volumes", "k8s", "pv", 3.4, 1.2).b("pvb", "PV backup notes", "", 4.6, 1.2)
  .n("es", "Elasticsearch", "logo", "elasticsearch", 3.4, 2.4).b("esb", "Snapshot or export", "", 4.6, 2.4)
  .n("mongo", "MongoDB", "logo", "mongodb", 3.4, 3.6).b("mb", "Backup and restore\nrunbook", "", 4.6, 3.6)
  .b("rest", "Restore validation", "ok", 4.6, 4.8)
  .g("obs", "Observability and cost", "ops", ["apps", "logs", "met", "ret", "alarm", "cost", "inc", "s3"], 20)
  .g("bk", "Backup and restore", "green", ["jen", "ebs", "pv", "pvb", "es", "esb", "mongo", "mb", "rest"], 20)
  .e("apps", "logs", "exitX=0.25;exitY=1;entryX=0.5;entryY=0;").e("apps", "met", "exitX=0.75;exitY=1;entryX=0.5;entryY=0;")
  .e("logs", "ret", "d").e("met", "alarm", "d").e("ret", "cost", "d").e("alarm", "inc", "d").e("s3", "cost", "r")
  .e("jen", "ebs", "r").e("pv", "pvb", "r").e("es", "esb", "r").e("mongo", "mb", "r")
  .e("mb", "rest", "d", "test restores", True).e("rest", "inc", "exitX=0;exitY=0.5;entryX=0.5;entryY=1;"))

d = add(D("project-04-iot-healthcare-ecs-migration", "AWS ECS/Fargate Migration and Cloud Operations", X=168))
(d.n("users", "Users", "res", "users", 0, 0).n("r53", "Route 53", "svc", "route_53", 1.1, 0)
  .n("cf", "CloudFront", "svc", "cloudfront", 2.2, 0).n("waf", "AWS WAF", "svc", "waf", 3.3, 0)
  .n("s3", "S3 frontend assets", "svc", "s3", 4.6, 0)
  .n("alb", "Application\nLoad Balancer", "res", "application_load_balancer", 3.3, 1.5).n("nat", "NAT Gateway", "res", "nat_gateway", 2.2, 1.5)
  .n("ecs", "ECS Fargate services", "svc", "fargate", 3.3, 2.9).n("rds", "RDS PostgreSQL", "svc", "rds", 2.2, 4.2)
  .n("doc", "DocumentDB", "svc", "documentdb_with_mongodb_compatibility", 3.3, 4.2)
  .n("redis", "ElastiCache Redis", "svc", "elasticache", 4.4, 4.2)
  .n("ecr", "Amazon ECR", "svc", "ecr", 0.6, 2.7).n("iam", "IAM task roles", "svc", "identity_and_access_management", 0.6, 3.7)
  .n("sg", "Security groups", "res", "permissions", 5.7, 1.5).n("sec", "Secrets Manager", "svc", "secrets_manager", 5.7, 2.6)
  .n("cw", "CloudWatch", "svc", "cloudwatch_2", 5.7, 3.6)
  .g("pub", "Public subnets", "public", ["alb", "nat"], 18).g("priv", "Private subnets", "private", ["ecs", "rds", "doc", "redis"], 20)
  .g("vpc", "VPC", "vpc", ["pub", "priv"], 18)
  .e("users", "r53", "r").e("r53", "cf", "r").e("cf", "waf", "r").e("waf", "s3", "r", "static").e("waf", "alb", "d")
  .e("alb", "ecs", "d").e("ecs", "rds", "exitX=0.5;exitY=1;entryX=0.5;entryY=0;").e("ecs", "doc", "d")
  .e("ecs", "redis", "exitX=0.5;exitY=1;entryX=0.5;entryY=0;").e("ecr", "ecs", "exitX=1;exitY=0.5;entryX=0;entryY=0.3;", "images")
  .e("iam", "ecs", "exitX=1;exitY=0.5;entryX=0;entryY=0.8;", "", True)
  .e("ecs", "sec", "exitX=1;exitY=0.3;entryX=0;entryY=0.5;").e("ecs", "cw", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;")
  .e("sg", "alb", "l", "", True))

d = add(D("project-05-fitness-wellness-windows-iis", "Windows IIS and AWS Hybrid Deployment"))
(d.n("srv", "Windows EC2\nor server", "svc", "ec2", 2.1, 0).b("agent", "CloudWatch agent", "info", 3.25, 0)
  .n("cw", "CloudWatch dashboard", "svc", "cloudwatch_2", 4.4, 0)
  .n("users", "Users", "res", "users", 0, 1.4).n("dns", "DNS", "res", "hosted_zone", 1.05, 1.4)
  .n("iis", "IIS on\nWindows Server", "logo", "windows", 2.1, 1.4).n("net", ".NET application", "logo", "dotnet", 3.25, 1.4)
  .n("wp", "WordPress site", "logo", "wordpress", 3.25, 2.6).n("db", "Database", "res", "generic_database", 4.4, 2.0)
  .n("ops", "DevOps operations", "res", "user", 1.05, 3.9).n("ps", "PowerShell runbook", "logo", "powershell", 2.1, 3.9)
  .b("bk", "Backup process", "", 3.25, 3.9).n("s3", "S3 or backup storage", "svc", "s3", 4.4, 3.9)
  .e("srv", "agent", "r").e("agent", "cw", "r").e("users", "dns", "r").e("dns", "iis", "r").e("iis", "net", "r")
  .e("iis", "wp", "exitX=0.8;exitY=1;entryX=0;entryY=0.5;").e("net", "db", "exitX=1;exitY=0.5;entryX=0.5;entryY=0;")
  .e("wp", "db", "exitX=1;exitY=0.5;entryX=0.5;entryY=1;").e("ops", "ps", "r")
  .e("ps", "iis", "exitX=0.3;exitY=0;entryX=0.3;entryY=1;", "deploy, restart", True).e("ps", "bk", "r").e("bk", "s3", "r"))

d = add(D("project-06-enterprise-automation-iac-monitoring", "Infrastructure as Code and Monitoring Automation"))
(d.n("git", "Git repository", "logo", "git", 0, 0).n("jen", "Jenkins CI", "logo", "jenkins", 1.1, 0)
  .b("dep", "Deployment automation", "info", 2.2, 0).n("helm", "Helm charts", "logo", "helm", 3.6, 0)
  .n("tf", "Terraform IaC", "logo", "terraform", 0.4, 1.3).n("ans", "Ansible configuration", "logo", "ansible", 1.9, 1.3)
  .b("dev", "Dev", "", 0.2, 2.6).b("qa", "QA", "", 1.15, 2.6).b("stg", "Stage", "", 2.1, 2.6)
  .n("k8s", "Kubernetes workloads", "logo", "kubernetes", 3.6, 1.3).n("apps", "Applications", "res", "container_1", 3.6, 2.6)
  .n("elk", "ELK and\nElasticsearch", "logo", "elasticsearch", 4.8, 2.6).b("dash", "Dashboards and reports", "ok", 4.8, 3.9)
  .n("sh", "Shell scripts", "logo", "linux", 0.2, 3.9).b("ops", "Daily operations", "", 1.3, 3.9)
  .g("envs", "Environments", "ops", ["dev", "qa", "stg"], 18)
  .e("git", "jen", "r").e("jen", "dep", "r").e("dep", "helm", "r").e("helm", "k8s", "d").e("k8s", "apps", "d")
  .e("tf", "envs", "exitX=0.5;exitY=1;entryX=0.4;entryY=0;", "provision").e("ans", "envs", "exitX=0.5;exitY=1;entryX=0.75;entryY=0;", "configure")
  .e("apps", "elk", "r", "logs").e("elk", "dash", "d").e("sh", "ops", "r"))

d = add(D("project-07-digital-media-kubernetes-monitoring", "Kubernetes Monitoring and Release Support", X=168))
(d.n("devs", "Developers", "res", "users", 0, 0).n("gh", "GitHub repositories", "logo", "github", 1.1, 0)
  .n("jen", "Jenkins master\nand agents", "logo", "jenkins", 2.2, 0).n("dock", "Docker images", "logo", "docker", 3.3, 0)
  .n("k8s", "Kubernetes runtime", "logo", "kubernetes", 4.4, 0).n("app", "Application\nworkloads", "k8s", "pod", 5.5, 0)
  .n("prom", "Prometheus metrics", "logo", "prometheus", 5.75, 1.4).n("graf", "Grafana dashboards", "logo", "grafana", 5.75, 2.8)
  .b("logs", "Application\nlogs", "", 4.55, 1.4, w=120).n("tf", "Terraform backend\n(versioned state)", "logo", "terraform", 0, 1.4)
  .n("s3", "S3 files and backups", "svc", "s3", 1.1, 1.4).n("ops", "Release support", "res", "user", 2.2, 2.8)
  .e("devs", "gh", "r").e("gh", "jen", "r").e("jen", "dock", "r").e("dock", "k8s", "r").e("k8s", "app", "r")
  .e("app", "prom", "exitX=0.85;exitY=1;entryX=0.5;entryY=0;").e("prom", "graf", "d").e("app", "logs", "exitX=0.15;exitY=1;entryX=1;entryY=0.5;")
  .e("tf", "s3", "r", "state")
  .e("ops", "jen", "u", "", True).e("ops", "k8s", "exitX=1;exitY=0.3;entryX=0.15;entryY=1;", "", True)
  .e("ops", "graf", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;", "", True))

# ===================== KSB Tech work (generic, no internal names) =====================
d = add(D("platform-work-restore-test-flow", "Database restore test flow"))
(d.n("bk", "Backup or snapshot", "logo", "mongodb", 0, 0).b("plan", "Plan the test case", "", 1.15, 0)
  .b("rs", "Restore to a\ntest target", "info", 2.3, 0).b("ver", "Compare document\ncounts and indexes", "ok", 3.45, 0)
  .b("rec", "Record the result", "", 4.6, 0)
  .b("c1", "Collection", "", 0, 1.3, h=40).b("c2", "Database", "", 0, 2.0, h=40).b("c3", "Point-in-time", "", 0, 2.7, h=40)
  .b("c4", "Full cluster", "", 0, 3.4, h=40).b("c5", "Overwrite", "", 0, 4.1, h=40)
  .b("ts", "Time-series data:\nseparate restore path,\ndesigned and tested", "warn", 3.45, 2.2)
  .b("doc", "Restore policy\nand runbook", "info", 4.6, 2.2).b("train", "Development team\ntrained", "ok", 4.6, 3.6)
  .g("cases", "Restore test cases", "ops", ["c1", "c2", "c3", "c4", "c5"], 16)
  .e("bk", "plan", "r").e("plan", "rs", "r").e("rs", "ver", "r").e("ver", "rec", "r")
  .e("cases", "plan", "exitX=1;exitY=0.15;entryX=0.5;entryY=1;").e("ver", "ts", "d", "time-series")
  .e("ts", "doc", "r").e("rec", "doc", "d").e("doc", "train", "d"))

d = add(D("platform-work-quality-gate-dependency-updates", "Merge request quality gate and central dependency updates"))
(d.n("dev", "Developer", "res", "user", 0, 0).n("mr", "Merge request", "logo", "gitlab", 1.15, 0)
  .b("ci", "GitLab CI pipeline", "info", 2.3, 0).b("gate", "Quality gate:\none linter per language,\nnew code only", "warn", 3.45, 0)
  .b("rev", "Review and merge", "ok", 4.6, 0).b("adv", "Starts as advice,\ncan be enforced later", "", 3.45, 1.5)
  .n("ren", "Nightly Renovate\nservice", "logo", "renovate", 0, 2.6).b("upd", "Dependency update\nmerge requests", "info", 1.15, 2.6)
  .b("pol", "Shared rules, rate limits,\nwaiting period for new\nreleases, security fixes", "", 0, 4.0, w=190)
  .b("waves", "Rolled out\nin waves", "", 1.6, 4.0)
  .g("dep", "Central dependency automation", "ops", ["ren", "upd", "pol", "waves"], 18)
  .e("dev", "mr", "r").e("mr", "ci", "r").e("ci", "gate", "r").e("gate", "rev", "r").e("gate", "adv", "d", "", True)
  .e("upd", "mr", "u", "same checks").e("ren", "upd", "r").e("pol", "ren", "u", "", True))

# ===================== Reference designs =====================
d = add(D("sre-reliability-loop", "SRE reliability loop (reference design)"))
(d.n("users", "Users", "res", "users", 0, 0).b("svc", "Service", "", 1.15, 0)
  .n("sli", "SLIs from metrics:\navailability, latency", "logo", "prometheus", 2.3, 0, w=170)
  .b("slo", "SLO target and\nerror budget", "info", 3.5, 0).b("alert", "Alert on error\nbudget burn rate", "warn", 4.65, 0)
  .b("det", "Page on-call\nand open incident", "warn", 4.65, 1.5).b("tri", "Triage and\nmitigate", "", 3.5, 1.5)
  .b("res", "Resolve and\nverify recovery", "", 2.3, 1.5).b("pm", "Blameless\npostmortem", "info", 1.15, 1.5)
  .b("act", "Action items\ninto the backlog", "ok", 0, 1.5)
  .b("pol", "Error budget policy:\nbudget spent means\nreliability work first", "", 3.5, -1.35, w=180)
  .n("dash", "Dashboards", "logo", "grafana", 2.3, -1.35)
  .e("users", "svc", "r").e("svc", "sli", "r").e("sli", "slo", "r").e("slo", "alert", "r").e("alert", "det", "d")
  .e("det", "tri", "l").e("tri", "res", "l").e("res", "pm", "l").e("pm", "act", "l")
  .e("act", "svc", "exitX=0.5;exitY=0;entryX=0.5;entryY=1;", "improve").e("slo", "pol", "u", "", True)
  .e("sli", "dash", "u", "", True))

d = add(D("aiops-assisted-operations", "AI-assisted operations (reference design)"))
(d.n("met", "Metrics", "logo", "prometheus", 0, 0).n("logs", "Logs", "logo", "elasticsearch", 0, 1.2)
  .b("ev", "Events and\ndeployment changes", "", 0, 2.4).b("col", "Collect and\nnormalise", "", 1.25, 1.2)
  .b("anom", "Anomaly detection", "info", 2.45, 0.55).b("grp", "Alert grouping", "info", 2.45, 1.85)
  .b("ai", "AI summary and\nsuggested runbook", "warn", 3.65, 1.2).n("hum", "Human approval", "res", "user", 4.85, 1.2)
  .b("act", "Action:\nrunbook step", "ok", 4.85, 2.6).b("aud", "Audit log", "", 3.65, 2.6)
  .b("r1", "Wrong suggestion:\na human approves", "", 0.6, 4.0, w=170).b("r2", "Data privacy:\nmask sensitive data", "", 1.85, 4.0, w=170)
  .b("r3", "Access limits:\nleast privilege", "", 3.1, 4.0, w=170).b("r4", "Audit log of\nevery action", "", 4.35, 4.0, w=170)
  .g("risk", "Risks and controls", "ops", ["r1", "r2", "r3", "r4"], 16)
  .e("met", "col", "exitX=1;exitY=0.5;entryX=0.5;entryY=0;").e("logs", "col", "r").e("ev", "col", "exitX=1;exitY=0.5;entryX=0.5;entryY=1;")
  .e("col", "anom", "exitX=1;exitY=0.3;entryX=0;entryY=0.5;").e("col", "grp", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;")
  .e("anom", "ai", "exitX=1;exitY=0.5;entryX=0.3;entryY=0;").e("grp", "ai", "exitX=1;exitY=0.5;entryX=0.3;entryY=1;")
  .e("ai", "hum", "r").e("hum", "act", "d", "approve").e("act", "aud", "l"))

d = add(D("platform-golden-path", "Platform golden path (reference design)"))
(d.n("git", "Git commit", "logo", "git", 0, 0).n("mr", "Merge request", "logo", "gitlab", 1.15, 0)
  .b("ci", "Reusable CI\ncomponents", "info", 2.3, 0).b("qg", "Quality gate", "warn", 3.45, 0)
  .n("img", "Versioned image", "logo", "docker", 4.6, 0).n("ren", "Central dependency\nupdates", "logo", "renovate", 1.15, 1.5)
  .n("k8s", "Kubernetes:\ndev, staging, production", "logo", "kubernetes", 3.45, 1.5, w=180)
  .n("gitops", "GitOps sync\n(Argo CD)", "logo", "argo", 4.6, 1.5).b("rb", "Rollback:\nrevert in Git", "warn", 5.75, 1.5)
  .b("probe", "Liveness and\nreadiness probes", "ok", 2.3, 3.0).b("bk", "Tested backups\nand restore", "ok", 3.45, 3.0)
  .n("obs", "Observability:\nmetrics, logs, alerts", "logo", "grafana", 4.6, 3.0, w=170)
  .e("git", "mr", "r").e("mr", "ci", "r").e("ci", "qg", "r").e("qg", "img", "r").e("img", "gitops", "d")
  .e("gitops", "k8s", "l").e("ren", "mr", "u", "update MRs").e("rb", "gitops", "l", "", True)
  .e("k8s", "probe", "exitX=0.2;exitY=1;entryX=0.5;entryY=0;").e("k8s", "bk", "d")
  .e("k8s", "obs", "exitX=0.8;exitY=1;entryX=0.5;entryY=0;"))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for d in DIAGRAMS:
        with open(os.path.join(OUT, d.name + ".drawio"), "w", encoding="utf-8") as f:
            f.write(d.xml())
    print(len(DIAGRAMS), "diagrams written")
