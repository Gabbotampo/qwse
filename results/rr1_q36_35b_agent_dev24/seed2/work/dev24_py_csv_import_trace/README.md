# importer

Loads contact lists exported as CSV (UTF-8, header row, any column order) into `Contact` objects.
Exports from office software may start with a byte-order mark and quote fields that contain commas
or quotes (RFC 4180). Blank lines are ignored.
