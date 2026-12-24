# Group 04 — Course and section data model

![Course and section data model](rendered/class_model.svg)

A course can have several sections. Each section has its own capacity,
preseeded sample occupancy and zero or more scheduled meetings. The catalog
displays the section’s capacity minus sample occupancy and active enrollments.

The [editable class and data model](class_model.puml) shows SQLite tables,
keys, relationships, and the store and enrollment operations. The
[schema](../src/store.py) is the implementation reference.
