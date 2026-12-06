# Email Finder & Verification Report

- **Founders evaluated:** 71
- **Confirmed:** 24
- **Likely:** 33
- **Unverified:** 14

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
| Pranav Raj | Chatwoot | chatwoot.com | pranav@chatwoot.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Liyas Thomas | Hoppscotch | hoppscotch.io | liyas@hoppscotch.io | likely | aspmx.l.google.com | catch_all_domain |
| Vamsi Kurama | Plane | plane.so | vamsi@plane.so | likely | aspmx.l.google.com | catch_all_domain |
| Suumit Shah | Dukaan | mydukaan.io | suumit@mydukaan.io | likely | aspmx.l.google.com | catch_all_domain |
| Satej Sirur | Rocketium | rocketium.com | satej@rocketium.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Rishen Kapoor | Toplyne | toplyne.io | rishen@toplyne.io | likely | aspmx.l.google.com | catch_all_domain |
| Nishant Modak | Last9 | last9.io | nishant@last9.io | likely | aspmx.l.google.com | catch_all_domain |
| Anshul Gupta | Facets.cloud | facets.cloud | anshul@facets.cloud | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Pratik Daga | DevDynamics | devdynamics.ai | pratik@devdynamics.ai | likely | aspmx.l.google.com | catch_all_domain |
| Rukmangada Kandyala | Testsigma | testsigma.com | rukmangada@testsigma.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Prantik Kumar | HyperVerge | hyperverge.co | prantik@hyperverge.co | unverified | smtp.google.com | smtp_rejected_recipient |
| Ranjan Reddy | Bureau | bureau.id | ranjan@bureau.id | likely | aspmx.l.google.com | catch_all_domain |
| Rohit Taneja | Decentro | decentro.tech | rohit@decentro.tech | likely | aspmx.l.google.com | catch_all_domain |
| Sahil Kini | Setu | setu.co | sahil@setu.co | likely | aspmx.l.google.com | catch_all_domain |
| Nishchay AG | Jar | myjar.app | nishchay@myjar.app | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Sambhav Jain | Fampay | famapp.in | sambhav@famapp.in | unverified | smtp.google.com | smtp_rejected_recipient |
| Ravish Naresh | Khatabook | khatabook.com | ravish@khatabook.com | likely | d366665a.ess.barracudanetworks.com | catch_all_domain |
| Bala Parthasarathy | Freo | freo.money | bala@freo.money | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Ankur Bhageria | Cashflo | cashflo.io | ankur@cashflo.io | likely | aspmx.l.google.com | catch_all_domain |
| Anubhav Jain | Rupifi | rupifi.com | anubhav@rupifi.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Udita Pal | Salt | salt.pe | udita@salt.pe | likely | smtp.google.com | catch_all_domain |
| Deepti Sanghi | Kodo | kodo.com | deepti@kodo.com | unverified | kodo-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Parth Garg | Vance | vance.tech | parth@vance.tech | likely | aspmx.l.google.com | catch_all_domain |
| Tarun Mehta | Ather Energy | atherenergy.com | tarun@atherenergy.com | likely | aspmx.l.google.com | catch_all_domain |
| Swapnil Jain | Ather Energy | atherenergy.com | swapnil@atherenergy.com | likely | aspmx.l.google.com | catch_all_domain |
| Arun Vinayak | Exponent Energy | exponent.energy | arun@exponent.energy | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Akshay Shekhar | Kazam | kazam.in | akshay@kazam.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Akshay Singhal | Log9 Materials | log9materials.com | akshay@log9materials.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Anmol Singh Jaggi | BluSmart | blu-smart.com | anmol@blu-smart.com | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Saurav Kumar | Euler Motors | eulermotors.com | saurav@eulermotors.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Amit Gupta | Yulu | yulu.bike | amit@yulu.bike | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Dev Arora | Alt Mobility | altmobility.co | dev@altmobility.co | unverified | none | no_mx_record |
| Pulkit Khurana | Battery Smart | batterysmart.in | pulkit@batterysmart.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Hemanth Aluru | TurnO | turno.club | hemanth@turno.club | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mayank Kale | Loop Health | loophealth.com | mayank@loophealth.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Harsimarbir Singh | Pristyn Care | pristyncare.com | harsimarbir@pristyncare.com | likely | aspmx.l.google.com | catch_all_domain |
| Anurag Prasad | Visit Health | getvisitapp.com | anurag@getvisitapp.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Dheeraj Jain | Redcliffe Labs | redcliffelabs.com | dheeraj@redcliffelabs.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mohit Kumar | Ultrahuman | ultrahuman.com | mohit@ultrahuman.com | likely | aspmx.l.google.com | catch_all_domain |
| Saloni Anand | Traya | traya.health | saloni@traya.health | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Rohan Verma | Breathe Well-being | breathewellbeing.in | rohan@breathewellbeing.in | unverified | none | no_mx_record |
| Aniruddha Sen | Kenko Health | kenkohealth.in | aniruddha@kenkohealth.in | unverified | none | no_mx_record |
| Guna Kakulapati | CureSkin | cureskin.com | guna@cureskin.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Dhruv Gupta | orangehealth | orangehealth.in | dhruv@orangehealth.in | likely | aspmx.l.google.com | catch_all_domain |
| Sharad Sanghi | Neysa | neysa.ai | sharad@neysa.ai | unverified | neysa-ai.mail.protection.outlook.com | smtp_rejected_recipient |
| Bhavish Aggarwal | Krutrim | olakrutrim.com | bhavish@olakrutrim.com | likely | aspmx.l.google.com | catch_all_domain |
