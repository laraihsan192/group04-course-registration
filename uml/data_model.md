# Group 04 — Course and section data model

![Course and section data model](rendered/data_model.svg)

A course can have several sections. Each section has its own capacity,
preseeded sample occupancy and zero or more scheduled meetings. The catalog
displays the section’s capacity minus sample occupancy and active enrollments.

The [editable ERD](data_model.puml) shows SQLite tables and keys. The
[class view](rendered/class_model.svg) adds operations from the store and
enrollment modules. The working increment implements the schema in `src/store.py`.
