from fpdf import FPDF


PAGES = [
    (
        "Page 1: Product Overview & System Requirements",
        "Welcome to the CloudSync Pro & SmartHub X1 Official Product Manual.\n\n"
        "1.1 Overview\n"
        "CloudSync Pro is an enterprise cloud storage and real-time synchronization platform paired "
        "with the SmartHub X1 edge gateway device. Together, they provide automated local caching, "
        "end-to-end AES-256 encryption, and zero-downtime failover for distributed teams.\n\n"
        "1.2 Supported Operating Systems\n"
        "- Windows 10 (version 21H2 or later) and Windows 11\n"
        "- macOS 13 Ventura, macOS 14 Sonoma, and macOS 15 Sequoia\n"
        "- Ubuntu 22.04 LTS and 24.04 LTS (64-bit x86 and ARM64)\n\n"
        "1.3 Hardware Specifications (SmartHub X1)\n"
        "- Processor: Quad-core ARM Cortex-A76 at 2.4 GHz\n"
        "- Memory: 8 GB LPDDR4X RAM\n"
        "- Local Cache Storage: 512 GB NVMe SSD\n"
        "- Network Ports: Dual 2.5GbE RJ45 Ethernet, Wi-Fi 6E (802.11ax)\n"
        "- Power Input: 12V DC, 3A (36W max power consumption)"
    ),
    (
        "Page 2: Initial Setup & Hardware Installation",
        "2.1 Unboxing the SmartHub X1\n"
        "Inside the box you will find the SmartHub X1 unit, a 12V/3A power adapter, one Cat6 Ethernet "
        "cable, and a wall-mounting bracket.\n\n"
        "2.2 Connecting the Hardware\n"
        "1. Connect the Cat6 Ethernet cable from your router to the WAN port (Port 1) on the SmartHub X1.\n"
        "2. Plug the 12V power adapter into the rear barrel jack.\n"
        "3. Wait 45 seconds for the front LED indicator to turn solid blue, indicating boot completion.\n\n"
        "2.3 Pairing with Your CloudSync Account\n"
        "1. Open the CloudSync Admin Portal at https://example.com.\n"
        "2. Navigate to Devices > Add Edge Hub and enter the 8-character serial code printed on the bottom label.\n"
        "3. Click 'Authorize Hub'. Synchronization begins automatically within 2 minutes."
    ),
    (
        "Page 3: Subscription Plans & Billing Policies",
        "3.1 Available Subscription Tiers\n"
        "- Basic Plan ($15/user/month): Includes 1 TB pooled storage, 30-day version history, and standard email support.\n"
        "- Premium Plan ($35/user/month): Includes 10 TB pooled storage, 1-year version history, SmartHub X1 integration, and 24/7 priority chat support.\n"
        "- Enterprise Plan ($75/user/month): Includes unlimited storage, 7-year compliance retention, SAML SSO, and a dedicated account manager.\n\n"
        "3.2 Billing Cycle & Invoices\n"
        "Subscriptions are billed monthly or annually on the 1st of each billing cycle. Annual plans receive a 20% discount. "
        "VAT and GST invoices are automatically generated in PDF format under Billing > Invoice History.\n\n"
        "3.3 Refund & Cancellation Policy\n"
        "Customers may cancel anytime. Cancellations take effect at the end of the current billing period. "
        "Full refunds are only issued within 14 days of initial purchase for annual plans."
    ),
    (
        "Page 4: Security, Encryption & Two-Factor Authentication",
        "4.1 Data Encryption Standards\n"
        "All files uploaded to CloudSync Pro are encrypted in transit using TLS 1.3 and at rest using AES-256-GCM. "
        "Customer-managed encryption keys (CMEK) are supported exclusively on the Enterprise Plan.\n\n"
        "4.2 Setting Up Two-Factor Authentication (2FA)\n"
        "1. Go to Account Settings > Security > Two-Factor Authentication.\n"
        "2. Scan the QR code using Google Authenticator, Authy, or 1Password.\n"
        "3. Enter the 6-digit verification code and download your 10 single-use recovery codes.\n\n"
        "4.3 SAML Single Sign-On (SSO)\n"
        "CloudSync Pro supports SAML 2.0 integration with Okta, Microsoft Entra ID, and OneLogin. "
        "Administrators must upload their Identity Provider (IdP) XML metadata file under Organization > SSO Settings."
    ),
    (
        "Page 5: API Rate Limits & Webhook Configuration",
        "5.1 REST API Authentication\n"
        "Authenticate API requests by passing a Bearer token in the Authorization header: "
        "'Authorization: Bearer cs_live_xxxxxxxxxxxx'. API keys expire every 90 days by default.\n\n"
        "5.2 API Rate Limits\n"
        "- Basic Plan: 60 requests per minute (RPM)\n"
        "- Premium Plan: 300 requests per minute (RPM)\n"
        "- Enterprise Plan: 1,200 requests per minute (RPM)\n"
        "Exceeding the rate limit returns HTTP status code 429 Too Many Requests with a Retry-After header.\n\n"
        "5.3 Webhooks\n"
        "Webhooks notify your server on events such as 'file.uploaded', 'file.deleted', and 'sync.failed'. "
        "Your endpoint must respond with HTTP 200 within 5 seconds, or CloudSync will retry up to 3 times with exponential backoff."
    ),
    (
        "Page 6: Troubleshooting & LED Error Codes",
        "6.1 SmartHub X1 LED Status Indicators\n"
        "- Solid Blue: Connected and operating normally.\n"
        "- Blinking Blue: Firmware update in progress. Do not unplug power.\n"
        "- Solid Amber: Local NVMe cache is over 90% full; older files are being evicted to cloud.\n"
        "- Blinking Red: Network connectivity lost. Check Ethernet cable on Port 1.\n"
        "- Solid Red: Hardware thermal warning or NVMe drive fault.\n\n"
        "6.2 Common Sync Errors\n"
        "- Error E101 (File Locked): Close the file in local applications before syncing.\n"
        "- Error E204 (Clock Skew): System clock differs from NTP server by more than 60 seconds.\n"
        "- Error E503 (Region Timeout): Temporary cloud storage node congestion; automatic retry occurs in 30 seconds."
    ),
    (
        "Page 7: Factory Reset & Warranty Support",
        "7.1 Performing a Factory Reset on SmartHub X1\n"
        "If the SmartHub X1 becomes unresponsive, perform a hardware factory reset:\n"
        "1. Keep the unit powered on.\n"
        "2. Insert a paperclip into the pinhole Reset button on the back panel.\n"
        "3. Press and hold for exactly 10 seconds until the LED flashes white three times.\n"
        "4. Release the button. The device will wipe local cache settings and reboot in 60 seconds.\n\n"
        "7.2 Hardware Warranty Coverage\n"
        "The SmartHub X1 includes a 2-year limited hardware warranty covering manufacturing defects. "
        "Accidental liquid damage, power surges without a surge protector, and unauthorized enclosure opening void the warranty.\n\n"
        "7.3 Contacting Technical Support\n"
        "Submit support tickets at https://example.com or email support@://example.com "
        "with your device serial number and diagnostic log bundle."
    ),
    (
        "Page 8: Compliance, Data Residency & Backups",
        "8.1 Regulatory Certifications\n"
        "CloudSync Pro is certified compliant with SOC 2 Type II, ISO/IEC 27001, GDPR, and HIPAA (with a signed BAA).\n\n"
        "8.2 Data Residency Regions\n"
        "During workspace creation, administrators can lock primary data storage to one of four regions:\n"
        "- US-East (Virginia)\n"
        "- EU-Central (Frankfurt)\n"
        "- AP-South (Mumbai)\n"
        "- AP-Northeast (Tokyo)\n"
        "Data never leaves the selected geographic region unless cross-region disaster recovery is explicitly enabled.\n\n"
        "8.3 Automated Snapshots\n"
        "Point-in-time snapshots run every 6 hours for Premium and Enterprise workspaces to protect against ransomware."
    ),
]

def create_manual(filename: str = "product_manual.pdf"):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    for title, body in PAGES:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7, body)

    pdf.output(filename)
    print(f"Successfully generated '{filename}' with {len(PAGES)} pages.")

if __name__ == "__main__":
    create_manual()
