# Meridian Ridge Facility — Security Architecture Specification

## 1. Purpose and scope

The Meridian Ridge facility trains and stores the frontier models of Halden Labs, a fictional AI developer. This document describes the security architecture of the facility as built. It covers the site and building, physical security, the network, the compute cluster, model weights and software, staff, suppliers and day-to-day operations. The facility is intended to protect the confidentiality of model weights against highly resourced state actors.
The architecture is reviewed at the start of each major hardware cycle. Security drawings, network diagrams and equipment inventories are treated as controlled documents. Changes to a protected boundary require review by both the site security lead and the system owner.
Equipment labels, circuit maps and room assignments are maintained by facilities. Temporary changes are dated and removed when the work is complete. The site retains the prior approved layout in its facilities archive.

## 2. Site and building layout

The facility is a single two-storey building on a fenced campus. Vehicles enter through a gate with a guard house and retractable barriers. The building is divided into two zones. The black zone holds reception, offices, meeting rooms, the canteen and the network operations room. The red zone holds the enclave hall, which contains the compute cluster and the weight store, as well as the security operations centre and a room of red-zone workstations. Staff pass from the black zone into the red zone through an airlock that requires a badge and a PIN.

Racks and other large equipment enter through a delivery route at the rear of the building. The red zone includes the enclave hall, the plant room and the service corridor.

{{C18}}

At night, two contract guards patrol the building. Their patrol route covers the perimeter, public areas and red-zone corridors.
The reception desk maintains a daily list of staffed entrances and closed areas. Fire doors and emergency exits are included in scheduled safety inspections. The loading dock and delivery routes are included in routine facilities inspections.

## 3. Physical security controls

{{C13}} {{C14}}

{{C15}} {{C16}}

{{C17}} Door alarms are reported to the security operations centre, which is staffed around the clock.
Visitor records are reconciled against reception badges at the end of each visit. Physical access cards are printed with an expiry date and return of a badge closes the associated visitor record.
The security operations centre reviews door, alarm and camera reports on each shift. Test access events and maintenance visits are identified in the shift log.

## 4. Network architecture

The red zone is air-gapped: it has no network connection to the black zone or to the internet, with the single exception of the one-way link described below. The black zone has an ordinary office network with internet access.

Software and data enter the red zone only through the transfer station, a kiosk in the airlock where removable media are scanned for malware before their contents are imported.

{{C19}}

Approved evaluation results leave the red zone through the one-way link to the black zone, where researchers use them to write reports. {{C24}}
Network diagrams identify all boundary equipment and administrative accounts. Connections not used for ordinary work remain disabled in configuration. Configuration exports are retained for quarterly network reviews.
The transfer station keeps a scan receipt for every media item and software package. Transfer logs record the source, destination, operator and time.

## 5. Compute cluster and hardware

The cluster consists of accelerator servers in the enclave hall, connected by a dedicated high-speed fabric, and a weight store built from NVMe storage servers. {{C20}}

{{C21}}

{{C22}}

{{C23}}

A failed server is not repaired on site. Its drives are removed for the destruction process, and the manufacturer ships a refurbished replacement unit under the warranty programme.
Each accelerator and storage node has an asset tag recorded in the hardware inventory. Asset details include serial number, installed firmware revision and rack position.
The cluster network carries training traffic and control traffic on separate virtual networks. Network switches in the enclave hall are configuration-managed, and spare units are stored in a locked equipment room.

## 6. Model weights, software and access

Weight files are kept in the weight store. Encryption at rest is provided by the built-in self-encryption of the weight store's NVMe drives. Training and evaluation jobs are scheduled by an orchestration service that runs on every cluster node.

{{C25}} {{C30}}

{{C27}}

{{C26}} The enclave audit log records administrative actions on red-zone systems, including logins, permission changes and configuration changes.

{{C29}}

{{C28}}
The orchestration service validates submitted jobs against an allowlist of approved training profiles. Jobs run with their submitted data and model directories mounted read-only when the profile does not require modification.
Administrative changes to cluster systems are recorded in the enclave audit log. Operators use named accounts rather than shared credentials for scheduled maintenance.
Software builds are created on a separate build system and copied to the transfer station in signed packages. The staging cluster uses representative accelerator hardware and non-production model data.

## 7. Staff and roles

About 140 people work at the facility. Around 120 are researchers. Eight enclave operators run the cluster and the weight store. A security team of twelve runs the security operations centre, access control and investigations. Twenty engineers maintain the hardware and software.

New staff undergo enhanced background screening, which takes up to three months. Until it is complete, new staff work only in the black zone.

{{C02}} {{C03}}

{{C01}}

{{C05}}

{{C06}}

{{C04}}

Researchers' evaluation outputs include binary artefacts, such as activation dumps and fine-tuned adapter files.
Staff receive an annual facilities briefing in addition to role-specific training. A roster records people assigned to red-zone, security and supplier duties.
Separation of duties is used for access requests, approval and implementation. Personnel changes are reflected in team rosters and access-review reports.

## 8. Suppliers and hardware supply chain

Halden buys accelerator servers, storage servers, network equipment, commercial software and security services from outside suppliers. Staff sign in to black-zone systems through a commercial single sign-on service hosted in the vendor's cloud.

{{C07}}

{{C08}}

{{C09}}

{{C10}}

{{C11}}

{{C12}}
The supplier register records service scope, supported hardware, contract owner and subcontractors. Procurement checks include end-of-support dates and replacement arrangements.
Incoming supplier documentation is retained with the receiving record. Questions about a product or component are resolved with the equipment owner before installation.
Site work by supplier personnel is booked in advance and listed on the daily access sheet. Supplier tools and cases are counted at entry and exit.

## 9. Operations

The network operations console is located in the network operations room. The network team uses it to administer boundary appliances and complete approved change work.

When the cluster fails outside working hours, the engineer on duty may request emergency elevation that grants enclave-operator rights for the incident. The duty security officer approves the elevation request through the normal out-of-hours process.

Decommissioned drives from the weight store are transferred to a locked destruction bin in the receiving bay and collected for disposal.
Racks arrive through the delivery entrance and are moved along the service corridor to the enclave hall.

Security incidents are handled by the security team under a written response plan, which is exercised twice a year. Scheduled maintenance is recorded and approved before implementation.
The network team maintains an inventory of firewall rules and documents changes before implementation. The operations team checks each export and maintenance record against the weekly activity report.
The security team reviews access, alarm and audit reports monthly. Exceptions are recorded with an owner and a review date. Quarterly exercises cover power loss, network faults and physical-alarm response.
The duty log names the staff member responsible for each overnight or weekend change. Work not completed by the end of a shift is carried into the next shift handover. Contractors confirm their departure time with reception.
