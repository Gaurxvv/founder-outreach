# Email Finder & Verification Report

- **Founders evaluated:** 180
- **Confirmed:** 87
- **Likely:** 59
- **Unverified:** 34

## Method Summary
1. Crawled public company pages (`/`, `/about`, `/about-us`, `/contact`, `/team`, `/people`, `/founders`, `/press`), `sitemap.xml`, internal links via BeautifulSoup (`mailto:` + obfuscated `[at]`), and public GitHub user email search (excluding LinkedIn).
2. Inferred domain email pattern when a matching personal address was found on public pages.
3. Generated ordered candidates (`first@`, `first.last@`, `flast@`, `f.last@`, `firstlast@`).
4. Validated syntax, resolved DNS MX records, probed for catch-all behavior, and checked SMTP `RCPT TO` (when port 25 is reachable).

## Results

| Founder | Startup | Domain | Email | Status | MX Host | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| Sanjay Mandava | Landeed | landeed.com | sanjay@landeed.com | confirmed | aspmx.l.google.com | public_page_and_mx_verified |
| Vivek Raghavan | Sarvam AI | sarvam.ai | vivek@sarvam.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Pratyush Kumar | Sarvam AI | sarvam.ai | pratyush@sarvam.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Utkarsh Saxena | Adalat AI | adalat.ai | utkarsh@adalat.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Arghya Bhattacharya | Adalat AI | adalat.ai | arghya@adalat.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Pranay Prateek | Signoz | signoz.io | pranay@signoz.io | confirmed | aspmx.l.google.com | public_page_and_mx_verified |
| Anshul Gupta | Facets.cloud | facets.cloud | anshul@facets.cloud | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Pranav Raj | Chatwoot | chatwoot.com | pranav@chatwoot.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Satej Sirur | Rocketium | rocketium.com | satej@rocketium.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Rukmangada Kandyala | Testsigma | testsigma.com | rukmangada@testsigma.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Rishen Kapoor | Toplyne | toplyne.io | rishen@toplyne.io | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Bala Parthasarathy | Freo | freo.money | bala@freo.money | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Nishchay AG | Jar | myjar.app | nishchay@myjar.app | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Deepti Sanghi | Kodo | kodo.com | deepti@kodo.com | confirmed | kodo-com.mail.protection.outlook.com | smtp_rcpt_accepted_non_catchall |
| Anubhav Jain | Rupifi | rupifi.com | anubhav@rupifi.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Rohit Taneja | Decentro | decentro.tech | rohit@decentro.tech | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Arun Vinayak | Exponent Energy | exponent.energy | arun@exponent.energy | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Akshay Shekhar | Kazam | kazam.in | akshay@kazam.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Akshay Singhal | Log9 Materials | log9materials.com | akshay@log9materials.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Swapnil Jain | Ather Energy | atherenergy.com | swapnil@atherenergy.com | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Pulkit Khurana | Battery Smart | batterysmart.in | pulkit@batterysmart.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Saurav Kumar | Euler Motors | eulermotors.com | saurav@eulermotors.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mayank Kale | Loop Health | loophealth.com | mayank@loophealth.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Hemanth Aluru | TurnO | turno.club | hemanth@turno.club | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Amit Gupta | Yulu | yulu.bike | amit@yulu.bike | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Dheeraj Jain | Redcliffe Labs | redcliffelabs.com | dheeraj@redcliffelabs.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Saloni Anand | Traya | traya.health | saloni@traya.health | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Anurag Prasad | Visit Health | getvisitapp.com | anurag@getvisitapp.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Guna Kakulapati | CureSkin | cureskin.com | guna@cureskin.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Nikunj Bajaj | TrueFoundry | truefoundry.com | nikunj@truefoundry.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Manish Jethani | Hevo Data | hevodata.com | manish@hevodata.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Aayush Ghosh Choudhury | Scrut Automation | scrut.io | aayush@scrut.io | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Srikrishnan Ganesan | Rocketlane | rocketlane.com | srikrishnan@rocketlane.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Siddharth Sridharan | Spendflo | spendflo.com | siddharth@spendflo.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Advait Ruia | SuperTokens | supertokens.com | advait@supertokens.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Raghu Ravinutala | Yellow.ai | yellow.ai | raghu@yellow.ai | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Paras Chopra | Wingify | wingify.com | paras@wingify.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Raj Koneru | Kore.ai | kore.ai | raj@kore.ai | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mohal Lalbhai | Matter | matter.in | mohal@matter.in | confirmed | matter-in.mail.protection.outlook.com | smtp_rcpt_accepted_non_catchall |
| Swapnil Jain | Observe.AI | observe.ai | swapnil@observe.ai | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Shubham Mishra | Pixis | pixis.ai | shubham@pixis.ai | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Prasanta Sarkar | Newtrace | newtrace.io | prasanta@newtrace.io | confirmed | newtrace-io.mail.protection.outlook.com | smtp_rcpt_accepted_non_catchall |
| Aravind Mani | River | rideriver.com | aravind@rideriver.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Avinash Sharma | ElectricPe | electricpe.com | avinash@electricpe.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Chitresh Sharma | Refyne | refyne.co.in | chitresh@refyne.co.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Pei-Fu Hsieh | Karbon Card | karboncard.com | peifu@karboncard.com | confirmed | karboncard-com.mail.protection.outlook.com | smtp_rcpt_accepted_non_catchall |
| Prashant Warier | Qure.ai | qure.ai | prashant@qure.ai | confirmed | qure-ai.mail.protection.outlook.com | smtp_rcpt_accepted_non_catchall |
| Madhur Jain | Varaha | varaha.earth | madhur.jain@varaha.earth | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Sujith Narayanan | Fi Money | fi.money | sujith@fi.money | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Pushkar Mukewar | Drip Capital | dripcapital.com | pushkar@dripcapital.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mudit Dandwate | Dozee | dozee.io | mudit@dozee.io | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Geetha Manjunath | Niramai | niramai.com | geetha@niramai.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mayank Banerjee | Even Healthcare | even.in | mayank@even.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Suhas Rajkumar | Simple Energy | simpleenergy.in | suhasrajkumar@simpleenergy.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Vasanth Kamath | Smallcase | smallcase.com | vasanth@smallcase.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Sudarshan Kamath | Smallest.ai | smallest.ai | sudarshan@smallest.ai | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Lalit Keshre | Groww | groww.in | lalit@groww.in | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Sojan Jose | Chatwoot | chatwoot.com | sojan@chatwoot.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Pravanjan Choudhury | Facets.cloud | facets.cloud | pravanjan@facets.cloud | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Mukund Jha | Emergent | emergent.sh | mukund@emergent.sh | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Kishore Natarajan | HyperVerge | hyperverge.co | kishore@hyperverge.co | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Kartik Hajela | Log9 Materials | log9materials.com | kartik@log9materials.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Piyush Verma | Last9 | last9.io | piyush@last9.io | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Siddharth Sikka | Battery Smart | batterysmart.in | siddharth@batterysmart.in | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Prateek Sachan | Bolna | bolna.dev | prateek@bolna.dev | confirmed | smtp.google.com | corroborated_gravatar_profile |
| Pratik Nyati | Decentro | decentro.tech | pratik@decentro.tech | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Abhishek Choudhary | TrueFoundry | truefoundry.com | abhishek@truefoundry.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Anugrah Shrivastava | Smallcase | smallcase.com | anugrah@smallcase.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Sumit Gwalani | Fi Money | fi.money | sumit@fi.money | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Harsh Jain | Groww | groww.in | harsh@groww.in | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Kaivalya Vohra | Zepto | zeptonow.com | kaivalya@zeptonow.com | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Aadit Palicha | Zepto | zeptonow.com | aadit@zeptonow.com | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Harshil Mathur | RazorpayX | razorpay.com | harshil@razorpay.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Shashank Kumar | RazorpayX | razorpay.com | shashank@razorpay.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Akash Sinha | Cashfree Payments | cashfree.com | akash@cashfree.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Khadim Batti | Whatfix | whatfix.com | khadim@whatfix.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Sunil Thomas | CleverTap | clevertap.com | sunil@clevertap.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Krish Subramanian | Chargebee | chargebee.com | krish@chargebee.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Vigneshwaran S | Rocketlane | rocketlane.com | vigneshwarans@rocketlane.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Sanjeev Barnwal | Meesho | meesho.com | sanjeev@meesho.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Vidit Aatrey | Meesho | meesho.com | vidit@meesho.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Ankit Sobti | Postman | postman.com | ankit@postman.com | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Kunal Shah | CRED | cred.club | kunal@cred.club | confirmed | smtp.google.com | smtp_rcpt_accepted_non_catchall |
| Deepinder Goyal | Zomato | zomato.com | deepinder@zomato.com | confirmed | aspmx.l.google.com | corroborated_gravatar_profile |
| Varun Dua | Acko | acko.com | varun@acko.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Sameer Nigam | PhonePe | phonepe.com | sameer@phonepe.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Nithin Kamath | Zerodha | zerodha.com | nithin@zerodha.com | confirmed | aspmx.l.google.com | smtp_rcpt_accepted_non_catchall |
| Aseem Gupta | SuperKalam | superkalam.com | aseem@superkalam.com | likely | smtp.google.com | catch_all_domain |
| Girish Redekar | Sprinto | sprinto.com | girish@sprinto.com | likely | aspmx.l.google.com | catch_all_domain |
| Achintya Gupta | Reo.Dev | reo.dev | achintya@reo.dev | likely | aspmx.l.google.com | catch_all_domain |
| Raghuveer Kodencheri | Sprinto | sprinto.com | raghuveer@sprinto.com | likely | aspmx.l.google.com | catch_all_domain |
| Nitish Sahni | Paasa | paasa.com | nitish@paasa.com | likely | smtp.google.com | catch_all_domain |
| Vimal Singh Rathore | SuperKalam | superkalam.com | vimal@superkalam.com | likely | smtp.google.com | catch_all_domain |
| Aniket Gupta | xPay | xpaycheckout.com | aniket@xpaycheckout.com | likely | SMTP.google.com | catch_all_domain |
| Piyush Agarwal | Reo.Dev | reo.dev | piyush@reo.dev | likely | aspmx.l.google.com | catch_all_domain |
| Abhishek Nayak | Appsmith | appsmith.com | abhishek@appsmith.com | likely | aspmx.l.google.com | catch_all_domain |
| Arpit Mohan | Appsmith | appsmith.com | arpit@appsmith.com | likely | aspmx.l.google.com | catch_all_domain |
| Snehil Khanor | Coupl | coupl.app | snehil@coupl.app | likely | eforward1.registrar-servers.com | mx_valid_smtp_unreachable |
| Rajoshi Ghosh | Hasura | hasura.io | rajoshi@hasura.io | likely | aspmx.l.google.com | catch_all_domain |
| Tanmai Gopal | Hasura | hasura.io | tanmai@hasura.io | likely | aspmx.l.google.com | catch_all_domain |
| Ankit Nayan | Signoz | signoz.io | ankit@signoz.io | likely | aspmx.l.google.com | pattern_inferred_catch_all_domain |
| Vamsi Kurama | Plane | plane.so | vamsi@plane.so | likely | aspmx.l.google.com | catch_all_domain |
| Nishant Modak | Last9 | last9.io | nishant@last9.io | likely | aspmx.l.google.com | catch_all_domain |
| Suumit Shah | Dukaan | mydukaan.io | suumit@mydukaan.io | likely | aspmx.l.google.com | catch_all_domain |
| Liyas Thomas | Hoppscotch | hoppscotch.io | liyas@hoppscotch.io | likely | aspmx.l.google.com | catch_all_domain |
| Pratik Daga | DevDynamics | devdynamics.ai | pratik@devdynamics.ai | likely | aspmx.l.google.com | catch_all_domain |
| Ranjan Reddy | Bureau | bureau.id | ranjan@bureau.id | likely | aspmx.l.google.com | catch_all_domain |
| Sahil Kini | Setu | setu.co | sahil@setu.co | likely | aspmx.l.google.com | catch_all_domain |
| Ankur Bhageria | Cashflo | cashflo.io | ankur@cashflo.io | likely | aspmx.l.google.com | catch_all_domain |
| Udita Pal | Salt | salt.pe | udita@salt.pe | likely | smtp.google.com | catch_all_domain |
| Parth Garg | Vance | vance.tech | parth@vance.tech | likely | aspmx.l.google.com | catch_all_domain |
| Ravish Naresh | Khatabook | khatabook.com | ravish@khatabook.com | likely | d366665a.ess.barracudanetworks.com | catch_all_domain |
| Tarun Mehta | Ather Energy | atherenergy.com | tarun@atherenergy.com | likely | aspmx.l.google.com | catch_all_domain |
| Harsimarbir Singh | Pristyn Care | pristyncare.com | harsimarbir@pristyncare.com | likely | aspmx.l.google.com | catch_all_domain |
| Mohit Kumar | Ultrahuman | ultrahuman.com | mohit@ultrahuman.com | likely | aspmx.l.google.com | catch_all_domain |
| Dhruv Gupta | orangehealth | orangehealth.in | dhruv@orangehealth.in | likely | aspmx.l.google.com | catch_all_domain |
| Soham Ganatra | Composio | composio.dev | soham@composio.dev | likely | aspmx.l.google.com | catch_all_domain |
| Bhavish Aggarwal | Krutrim | olakrutrim.com | bhavish@olakrutrim.com | likely | aspmx.l.google.com | catch_all_domain |
| Achuthanand Ravi | Kula | kula.ai | achuthanand@kula.ai | likely | aspmx.l.google.com | catch_all_domain |
| Rohit Agarwal | Portkey | portkey.ai | rohit@portkey.ai | likely | mxa-00169c01.gslb.pphosted.com | mx_valid_smtp_unreachable |
| Vishal Karve | Zipy | zipy.ai | vishal@zipy.ai | likely | aspmx.l.google.com | catch_all_domain |
| Sneha Roy | Murf AI | murf.ai | sneha@murf.ai | likely | aspmx.l.google.com | catch_all_domain |
| Jo Aggarwal | Wysa | wysa.io | jo@wysa.io | likely | aspmx.l.google.com | catch_all_domain |
| Tushar Vashisht | HealthifyMe | healthifyme.com | tushar@healthifyme.com | likely | aspmx.l.google.com | catch_all_domain |
| Ashish Sonone | Khatabook | khatabook.com | ashish@khatabook.com | likely | d366665a.ess.barracudanetworks.com | catch_all_domain |
| Shashank Avadhani | Alyve Health | alyve.health | shashank@alyve.health | likely | aspmx.l.google.com | catch_all_domain |
| Rohit Raj | Toplyne | toplyne.io | rohit@toplyne.io | likely | aspmx.l.google.com | catch_all_domain |
| Vihar Kurama | Plane | plane.so | vihar@plane.so | likely | aspmx.l.google.com | catch_all_domain |
| Nikhil Kumar | Setu | setu.co | nikhil@setu.co | likely | aspmx.l.google.com | catch_all_domain |
| Amritanshu Vardhan | Simplismart | simplismart.ai | amritanshu@simplismart.ai | likely | aspmx.l.google.com | catch_all_domain |
| Vaibhav Mehra | Maxim AI | getmaxim.ai | vaibhav@getmaxim.ai | likely | aspmx.l.google.com | catch_all_domain |
| Vrushank Vyas | Portkey | portkey.ai | vrushank@portkey.ai | likely | mxa-00169c01.gslb.pphosted.com | mx_valid_smtp_unreachable |
| Tarun Bhambra | orangehealth | orangehealth.in | tarun@orangehealth.in | likely | aspmx.l.google.com | catch_all_domain |
| Karan Vaidya | Composio | composio.dev | karan@composio.dev | likely | aspmx.l.google.com | catch_all_domain |
| Akshay Deo | Maxim AI | getmaxim.ai | akshay@getmaxim.ai | likely | aspmx.l.google.com | catch_all_domain |
| Raviteja Dodda | MoEngage | moengage.com | raviteja@moengage.com | likely | aspmx.l.google.com | catch_all_domain |
| Abhinav Asthana | Postman | postman.com | abhinav@postman.com | likely | aspmx.l.google.com | catch_all_domain |
| Nakul Aggarwal | BrowserStack | browserstack.com | nakul@browserstack.com | likely | smtp.google.com | catch_all_domain |
| Girish Mathrubootham | Freshworks | freshworks.com | girish@freshworks.com | likely | aspmx.l.google.com | catch_all_domain |
| Ritesh Arora | BrowserStack | browserstack.com | ritesh@browserstack.com | likely | smtp.google.com | catch_all_domain |
| Sriharsha Majety | Swiggy | swiggy.com | sriharsha@swiggy.com | likely | aspmx.l.google.com | catch_all_domain |
| Yashish Dahiya | PolicyBazaar | policybazaar.com | yashish@policybazaar.com | likely | pbpartner.in.tmes-in.trendmicro.com | mx_valid_smtp_unreachable |
| Abhiraj Singh Bhal | Urban Company | urbancompany.com | abhiraj@urbancompany.com | likely | aspmx.l.google.com | catch_all_domain |
| Peyush Bansal | Lenskart | lenskart.com | peyush@lenskart.com | likely | mxa-00ac8d01.gslb.pphosted.com | catch_all_domain |
| Vijay Shekhar Sharma | Paytm | paytm.com | vijay@paytm.com | likely | aspmx.l.google.com | catch_all_domain |
| Kamesh Goyal | Digit Insurance | godigit.com | kamesh@godigit.com | likely | cluster-c.mailcontrol.com | catch_all_domain |
| Hemant Phalak | Entvin | entvin.com | hemant@entvin.com | unverified | none | no_mx_record |
| Sanskar Jain | Entvin | entvin.com | sanskar@entvin.com | unverified | none | no_mx_record |
| Anuj Srivastava | OnFinance AI | onfinance.ai | anuj@onfinance.ai | unverified | none | no_mx_record |
| Priyesh Srivastava | OnFinance AI | onfinance.ai | priyesh@onfinance.ai | unverified | none | no_mx_record |
| Jitin Bhasin | SaveIN | savein.app | jitinbhasin@savein.app | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Dev Arora | Alt Mobility | altmobility.co | dev@altmobility.co | unverified | none | no_mx_record |
| Aniruddha Sen | Kenko Health | kenkohealth.in | aniruddha@kenkohealth.in | unverified | none | no_mx_record |
| Rohan Verma | Breathe Well-being | breathewellbeing.in | rohan@breathewellbeing.in | unverified | none | no_mx_record |
| Prantik Kumar | HyperVerge | hyperverge.co | prantikkumar@hyperverge.co | unverified | smtp.google.com | smtp_rejected_recipient |
| Sambhav Jain | Fampay | famapp.in | sambhavjain@famapp.in | unverified | smtp.google.com | smtp_rejected_recipient |
| Sharad Sanghi | Neysa | neysa.ai | sharadsanghi@neysa.ai | unverified | neysa-ai.mail.protection.outlook.com | smtp_rejected_recipient |
| Vijay Rayapati | Atomicwork | atomicwork.com | vijayrayapati@atomicwork.com | unverified | atomicwork-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Anmol Singh Jaggi | BluSmart | blu-smart.com | anmoljaggi@blu-smart.com | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Narayan Subramaniam | Ultraviolette | ultraviolette.com | narayansubramaniam@ultraviolette.com | unverified | ultraviolette-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Rajat Verma | Lohum | lohum.com | rajatverma@lohum.com | unverified | mx.zoho.in | smtp_rejected_recipient |
| Akshit Bansal | Statiq | statiq.in | akshitbansal@statiq.in | unverified | statiq-in.mail.protection.outlook.com | smtp_rejected_recipient |
| Rajesh Gupta | Recyclekaro | recyclekaro.com | rajeshgupta@recyclekaro.com | unverified | recyclekaro-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Pallavi Shrivastava | Progcap | progcap.com | pallavishrivastava@progcap.com | unverified | progcap-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Jitendra Gupta | Jupiter | jupiter.money | jitendragupta@jupiter.money | unverified | jupitermoney.in.tmes-in.trendmicro.com | smtp_rejected_recipient |
| Madhusudanan R | M2P Fintech | m2pfintech.com | madhusudananr@m2pfintech.com | unverified | m2pfintech-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Rahul Mathur | BimaPe | bimape.com | rahul@bimape.com | unverified | none | no_mx_record |
| Aprameya Radhakrishna | Koo | kooapp.com | aprameyaradhakrishna@kooapp.com | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Yashish Dahiya | Fyle | fylehq.com | yashishdahiya@fylehq.com | unverified | fylehq-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Kush Taneja | Fampay | famapp.in | kushtaneja@famapp.in | unverified | smtp.google.com | smtp_rejected_recipient |
| Nitin Gupta | Uni Cards | uni.cards | nitingupta@uni.cards | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Raghunandan G | Zolve | zolve.com | raghunandang@zolve.com | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Nilesh Patel | LeadSquared | leadsquared.com | nileshpatel@leadsquared.com | unverified | leadsquared-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Chaitanya Peddi | Darwinbox | darwinbox.com | chaitanyapeddi@darwinbox.com | unverified | darwinbox-com.mail.protection.outlook.com | smtp_rejected_recipient |
| Misbah Ashraf | Jar | myjar.app | misbahashraf@myjar.app | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Sankalp Sinha | Exponent Energy | exponent.energy | sankalpsinha@exponent.energy | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Amogh Deshmukh | Loop Health | loophealth.com | amoghdeshmukh@loophealth.com | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Ramakant Sharma | CureSkin | cureskin.com | ramakantsharma@cureskin.com | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Jaya Kishore Reddy | Yellow.ai | yellow.ai | jayareddy@yellow.ai | unverified | aspmx.l.google.com | smtp_rejected_recipient |
| Rajan Bajaj | Slice | sliceit.com | rajanbajaj@sliceit.com | unverified | sliceit-com.mail.protection.outlook.com | smtp_rejected_recipient |
