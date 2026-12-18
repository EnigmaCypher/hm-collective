H&M Collective - PDF editions
=============================

When a customer buys the PDF edition of a book, the store looks in this folder for a
file named after the book's slug:

    ebooks/<slug>.pdf

for example  ebooks/introduction-to-algorithms-cormen.pdf

* If the file is here, the customer downloads it.
* If it is not, the store generates a short sample PDF instead, stamped with the
  customer's name and order number, which explains that the real file has not been
  added yet.

You can see each book's file name in the admin dashboard: open a book with Edit and
look under "PDF file". The table there also marks each PDF as "File added" or "Sample".

Only add PDFs you have the right to sell: files from the publisher or author, or works
whose licence allows redistribution. Selling copies of commercial textbooks without a
licence is copyright infringement.

Files in this folder are never served directly: the only way to get one is through a
signed-in customer's paid order.
