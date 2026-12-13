"""Builds the template book (fictitious data): python3 example.py OUTDIR"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.dont_write_bytecode = True
import booklib as b

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)

# L2: (x, y, w, h, label, kind)
nodes = {'app': (20, 40, 130, 190, 'Client', 'svc'), 'orch': (240, 40, 220, 52, 'orch-order-\nservice', 'svc'),
         'db': (580, 44, 160, 44, 'Order DB', 'store'), 'q': (240, 150, 220, 44, 'topic: payment req', 'topic'),
         'proc': (240, 260, 220, 52, 'proc-payment-\nconsumer', 'svc'), 'eng': (580, 260, 160, 52, 'Payment\ngateway', 'store')}
edges = [('app', 'orch', [(150, 66), (240, 66)], 'http', 'A1', (195, 66)),
         ('orch', 'db', [(460, 66), (580, 66)], 'data', 'A2', (520, 66)),
         ('orch', 'q', [(350, 92), (350, 150)], 'kafka', 'A3', (350, 121)),
         ('q', 'proc', [(350, 194), (350, 260)], 'kafka', 'A4', (350, 227)),
         ('proc', 'eng', [(460, 286), (580, 286)], 'http', 'A5', (520, 286))]
bands = [(210, 14, 550, 320, 'Flow A: create order')]
names = ['Client', 'orch-order-service', 'proc-payment-consumer', 'Payment gateway']

figs = {
 'L2': b.graph(nodes, edges, bands, width=780, height=350, label='L2'),
 'L3': b.l3(names, [('msg', 0, 1, 'A1', 'POST /api/v1/orders', False), ('task', 1, 'A2', 'validate and save as PENDING'),
                    ('task', 1, 'A3', 'produce payment request'), ('msg', 1, 0, 'A4', 'orderId', True),
                    ('task', 2, 'B1', 'consume, skip if already paid'), ('msg', 2, 3, 'B2', 'POST /v1/charges', False),
                    ('msg', 3, 2, 'B3', 'charge result', True), ('task', 2, 'B4', 'update order status')], 'L3'),
 'SEQ': b.seq(names[:3], [b.M(0, 1, 'POST /api/v1/orders'), b.N(1, 'validate'), b.M(1, 2, 'produce payment req'), b.M(1, 0, 'orderId', True)], 'sequence'),
 'CHART': b.flowchart([('start', 'order request'), ('gate', 'request valid? (P1)', 'no', 'reply error'),
                       ('opt', 'member discount on? (P2)', 'yes', 'apply discount'), ('end', 'reply orderId')], 'flow chart'),
}

pages = {
 'start.md': '# Start here\n\nAll flows in one picture.\n\nL2\n\n| # | What happens |\n| --- | --- |\n| A1 | client creates an order |\n| A3, A4 | payment runs in the background |\n',
 'summary.md': '# Flow A: summary and flow chart\n\n## TL;DR\n\n**Create an order and charge it later.**\n\n| Who | Does |\n| --- | --- |\n| Client | 1. send the order<br>2. keep `orderId` |\n| We | 1. validate and save<br>2. queue the payment |\n| We -> gateway | `POST /v1/charges` |\n\n**Result:** `PAID` or `FAILED`\n\n## Flow chart\n\nCHART\n',
 'detail.md': '# Flow A: L3 and sequence\n\n## L3\n\nL3\n\n## Sequence\n\nSEQ\n',
 'api.md': '# Flow A: request and response\n\n```json\n{ "itemId": "A-1", "qty": 2 }\n```\n\n```json\n{ "code": "0000", "data": { "orderId": "..." } }\n```\n\n## Read the code in this order\n\n| # | Repo | File |\n| --- | --- | --- |\n| 1 | orch-order-service | `main.go` |\n',
 'spec.md': '# Flow A: spec vs our flow\n\nSpec: title, version, date, link.\n\n| Item | Spec says | Our code does | Status |\n| --- | --- | --- | --- |\n| Retry | send an idempotency key | no key sent (`client.go`) | differs |\n| Timeout | 30s | 10s | differs |\n| Signature | HMAC | HMAC (`sign.go`) | matches |\n',
 'open.md': '# Open questions\n\n| # | Question | Status |\n| --- | --- | --- |\n| Q1 | Who retries a failed charge? | waiting for owner |\n',
}
for name, text in pages.items():
    (out / name).write_text(text)
items = [('start.md', None), ('summary.md', 'Flow A: create order'), ('detail.md', None), ('api.md', None), ('spec.md', None), ('open.md', 'Wrap-up')]
b.build('Template book', [(out / f, part) for f, part in items], out / 'template.html', figs)
(out / 'overview.drawio').write_text(b.drawio(nodes, edges, bands))
print('ok', out / 'template.html')
