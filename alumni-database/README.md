# VJC Alumni Database (staff only)

The page reads the alumni Google Sheet through Google Apps Script. The sheet does not need to be published or shared publicly.

- `Code.gs` checks that the visitor is on the approved staff list, then sends the rows. Students also have vjc.edu.sg accounts, so the school domain alone is not enough.
- `Index.html` is the page.

Never add alumni details or a "Publish to web" link to these files: this repository is public.

## Set up (once, by the sheet's owner)
1. Open the alumni sheet and choose **Extensions > Apps Script**. If there is already code there, stop and check what it does first.
2. Replace the contents of `Code.gs` with this folder's `Code.gs`.
3. Choose **+ > HTML**, name the file `Index` (Apps Script adds `.html`), and replace its contents with this folder's `Index.html`. Save.
4. In the sheet, add a tab named `Access` and list approved staff emails in column A, one per row, including your own. Only give trusted staff edit access to the sheet, because editors can change this list.
5. Choose **Deploy > New deployment**, then the gear icon > **Web app**. Set **Execute as** to **Me**, and **Who has access** to **Anyone within** your school's domain. Never choose "Anyone".
6. Choose **Deploy**, approve the permission request, and copy the web app URL (it ends in `/exec`).
7. Open the URL to check that the records load, then check that a student account (or any account not on the list) is refused.
8. In Google Sites, delete the old embed, then choose **Insert > Embed > By URL**, paste the URL, resize the box and publish.
9. In the sheet, choose **File > Share > Publish to web > Stop publishing**.

## Add or remove staff
Edit the `Access` tab. It takes effect the next time someone loads the page, with no need to deploy again.

## Update
Edit the files in Apps Script, then choose **Deploy > Manage deployments > Edit (pencil) > Version: New version > Deploy**. The URL stays the same. Changes to the sheet itself show up when the page is reloaded.
