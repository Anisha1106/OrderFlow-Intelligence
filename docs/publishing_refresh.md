# OrderFlow Intelligence — Conditional Publishing and Refresh Guide

This is a setup guide, not a claim that the report has been published. The Power BI license, tenant settings, PostgreSQL host, gateway, and Windows Power BI Desktop environment have not been verified.

## Connect Power BI Desktop to PostgreSQL

1. Open Power BI Desktop and select **Home > Get data > PostgreSQL database**.
2. Enter the PostgreSQL server (host and optional port, such as `localhost:5432`) and database (`orderflow_intelligence`).
3. Choose **Import** for this portfolio model, then authenticate with a PostgreSQL username/password that has read access to `dw`.
4. In Navigator, select the `dw` dimensions and facts, then select **Load**. Rename the imported model tables to the friendly aliases used in `docs/dax_measures.md` if Power BI shows schema/table names.
5. Create relationships, DAX, and visuals only after confirming the imported counts and SQL checks.

Power BI Desktop has included the PostgreSQL Npgsql provider since December 2019. Current on-premises gateway releases include the provider as of June 2025; verify installed versions before adding a separate provider.

## Before publishing

Verify:

- Power BI Desktop is available on a supported Windows environment and the report has been saved as `OrderFlow_Intelligence.pbix`.
- SQL quality checks pass and the Power BI totals reconcile with SQL.
- The account can sign in to Power BI service and has access to the intended workspace.
- The workspace license/capacity and intended viewers' licenses permit the planned sharing. A Power BI Free user can create/use content for personal use; sharing/collaboration generally requires Pro/PPU or qualifying Premium/Fabric capacity. Pro users can collaborate with Pro users in shared capacity; PPU workspace consumers also need PPU unless the content is in qualifying capacity. Confirm the current tenant and recipient situation before promising access.
- If PostgreSQL is on-premises/local, a supported on-premises data gateway is installed on an always-on Windows machine that can reach the PostgreSQL. The gateway must be online and mapped to the same PostgreSQL/database source used by the PBIX. The gateway connection needs valid PostgreSQL database credentials with read access to the reporting schema.
- No credentials are saved in the PBIX documentation, repository, or screenshots.

## Publish from Power BI Desktop

1. Open the verified `OrderFlow_Intelligence.pbix` in Power BI Desktop.
2. Select **Home > Publish** (or **File > Publish > Publish to Power BI**).
3. Sign in with the account that has access to the target workspace.
4. Select the intended workspace, then select **Select**.
5. When the publish completes, open the report link and check all three pages.
6. In the workspace, verify that both the report and its semantic model appear.

Power BI service edits do not save back into the original Desktop PBIX. Keep the PBIX as the editable source file and maintain a backup before republishing over an existing semantic model.

## Configure the PostgreSQL connection and scheduled refresh

For a local/on-premises PostgreSQL source:

1. In Power BI service, open the target workspace.
2. Find the OrderFlow semantic model, open its **More options (...) > Settings**.
3. Open **Gateway and cloud connections**. Select the online gateway and map the PostgreSQL data source to the server/database used by the report.
4. Open **Data source credentials** and configure the approved authentication method. Do not paste credentials into project files or chat.
5. Under **Refresh**, open **Schedule refresh**.
6. Turn **Configure a refresh schedule** on. Select a frequency/time that the source server and gateway can support, then select **Apply**.
7. Set refresh failure notifications for the semantic model owner.
8. Select **Refresh now** once. Then inspect **Refresh history** for a successful refresh and open the report to check updated visuals.

Power BI currently documents up to **8 scheduled refreshes per day for Pro** and **48 per day for PPU or qualifying Premium/Fabric capacity**. These are service limits, not a recommendation to refresh at that frequency. Schedules can pause after inactivity and can be disabled after repeated failures; check the current service page when configuring the workspace.

## If setup does not allow refresh

- If the server cannot be reached from a gateway host, keep the report local and do not claim scheduled refresh is configured.
- If only personal use is licensed, publish to a personal workspace only if the account and tenant permit it; do not promise that another person can view it.
- If the gateway is offline or the source credentials are invalid, resolve those settings before scheduling refresh.
- Record the result as **not available in this setup** rather than presenting the feature as completed.

- PostgreSQL connector: [Power Query PostgreSQL connector](https://learn.microsoft.com/en-us/power-query/connectors/postgresql)

## Microsoft references

- [Publish semantic models and reports from Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-upload-desktop-files)
- [Configure scheduled refresh](https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-scheduled-refresh)
- [Refresh semantic models created from local Power BI Desktop files](https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-desktop-file-local-drive)
- [Power BI service features by license type](https://learn.microsoft.com/en-us/power-bi/fundamentals/service-features-license-type)
