# Email Finder & Verification Report

- **Founders evaluated:** 25
- **Confirmed:** 5
- **Likely:** 14
- **Unverified:** 6

## Method Summary
1. Extracted startup domain from `startups.domain` and queried public company pages (`/`, `/about`, `/contact`, `/team`, and `source_url`, excluding LinkedIn).
2. Inferred domain email pattern when a matching personal address was found on public pages.
3. Generated ordered candidates (`first@`, `first.last@`, `flast@`, `f.last@`, `firstlast@`).
4. Validated syntax, resolved DNS MX records, probed for catch-all behavior, and checked SMTP `RCPT TO` (when port 25 is reachable).

## Results

| Founder | Startup | Domain | Email | Status | MX Host | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| Vivek Raghavan | Sarvam AI | sarvam.ai | vivek@sarvam.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Pratyush Kumar | Sarvam AI | sarvam.ai | pratyush@sarvam.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Girish Redekar | Sprinto | sprinto.com | girish@sprinto.com | likely | aspmx.l.google.com | catch_all_domain |
| Raghuveer Kodencheri | Sprinto | sprinto.com | raghuveer@sprinto.com | likely | aspmx.l.google.com | catch_all_domain |
| Anuj Srivastava | OnFinance AI | onfinance.ai | anuj@onfinance.ai | unverified | none | no_mx_record |
| Priyesh Srivastava | OnFinance AI | onfinance.ai | priyesh@onfinance.ai | unverified | none | no_mx_record |
| Achintya Gupta | Reo.Dev | reo.dev | achintya@reo.dev | likely | aspmx.l.google.com | catch_all_domain |
| Piyush Agarwal | Reo.Dev | reo.dev | piyush@reo.dev | likely | aspmx.l.google.com | catch_all_domain |
| Aseem Gupta | SuperKalam | superkalam.com | aseem@superkalam.com | likely | smtp.google.com | catch_all_domain |
| Vimal Singh Rathore | SuperKalam | superkalam.com | vimal@superkalam.com | likely | smtp.google.com | catch_all_domain |
| Arghya Bhattacharya | Adalat AI | adalat.ai | arghya@adalat.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Utkarsh Saxena | Adalat AI | adalat.ai | utkarsh@adalat.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Sanskar Jain | Entvin | entvin.com | sanskar@entvin.com | unverified | none | no_mx_record |
| Hemant Phalak | Entvin | entvin.com | hemant@entvin.com | unverified | none | no_mx_record |
| Sanjay Mandava | Landeed | landeed.com | sanjay@landeed.com | confirmed | aspmx.l.google.com | public_page_and_mx_verified |
| Jitin Bhasin | SaveIN | savein.app | jitin@savein.app | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Nitish Sahni | Paasa | paasa.com | nitish@paasa.com | likely | smtp.google.com | catch_all_domain |
| Aniket Gupta | xPay | xpaycheckout.com | aniket@xpaycheckout.com | likely | SMTP.GOOGLE.com | catch_all_domain |
| Snehil Khanor | Coupl | coupl.app | snehil@coupl.app | unverified | eforward1.registrar-servers.com | smtp_rejected_recipient |
| Abhishek Nayak | Appsmith | appsmith.com | abhishek@appsmith.com | likely | aspmx.l.google.com | catch_all_domain |
| Arpit Mohan | Appsmith | appsmith.com | arpit@appsmith.com | likely | aspmx.l.google.com | catch_all_domain |
| Tanmai Gopal | Hasura | hasura.io | tanmai@hasura.io | likely | aspmx.l.google.com | catch_all_domain |
| Rajoshi Ghosh | Hasura | hasura.io | rajoshi@hasura.io | likely | aspmx.l.google.com | catch_all_domain |
| Pranay Prateek | Signoz | signoz.io | pranay@signoz.io | likely | aspmx.l.google.com | catch_all_domain |
| Ankit Nayan | Signoz | signoz.io | ankit@signoz.io | likely | aspmx.l.google.com | catch_all_domain |
