# Plugged In Promos troubleshooting

## Install or update the plugin

1. If you downloaded the **Student Pack**, extract that ZIP on your computer. Open the extracted folder.
2. Find the file named **plugged-in-promos-** followed by the version and **.zip**. Leave this file zipped. If you downloaded the standalone installer, use it directly.
3. In WordPress, go to **Plugins → Add Plugin → Upload Plugin**. Select the installer ZIP, then click **Install Now** and **Activate**. On an existing site, back up first and use WordPress’s **Replace current with uploaded** prompt to update the same plugin.
4. Open **Settings → Plugged In Promos**.

| WordPress message or symptom | What to check |
| --- | --- |
| “The package could not be installed. No valid plugins were found.” | Select the inner installer ZIP. If you already used that file, download a fresh copy and confirm your computer kept it zipped. |
| “Requires a newer version of WordPress” or “requires a newer version of PHP” | Check **Tools → Site Health → Info**. The plugin requires WordPress 6.4 or newer and PHP 7.4 or newer. |
| Can't upload, create a directory or copy files | Send your host the exact WordPress error so they can check the upload limit, available disk space or file permissions. |
| “Plugin could not be activated because it triggered a fatal error” | Ask your host for the relevant PHP error entry from the time of the attempt. WordPress handles upload and early activation errors before the plugin log is available. |
| Promo doesn't appear | Confirm the offer is active and the placement is saved. Clear the affected page cache and open the published post in a private window. |
| Automatic placement doesn't appear | On a build with Automatic placement, review and activate the rule after saving. Confirm the published post matches the scope and isn't explicitly excluded. A manual promo or synced pattern suppresses automatic placement. |

## Send the details to support

Open **Settings → Plugged In Promos → Troubleshooting** and copy the environment line and relevant error code. The log keeps the last 30 errors returned by plugin admin actions. Include the ZIP filename, the step that failed and the exact on-screen error. If installation failed, send those details with your WordPress and PHP versions. Remove credentials and private paths from anything you share.
