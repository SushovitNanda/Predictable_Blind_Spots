# Ashcombe Site — Description of Security Design

## 1. What this document covers

Halden Labs, a fictional AI developer, uses the Ashcombe site to train and hold its frontier models. The sections below set out the security design of the site as it was actually built: the people who work there, the companies that supply it, its network, its servers, how model parameters and software are handled, the building and its physical protections, and routine operations. The design goal is to keep model parameters confidential in the face of state actors with extensive resources.
The design is reviewed whenever a major hardware purchase is approved. Security drawings, network diagrams and equipment inventories are controlled documents. The security lead and system owner must both review a change to a protected boundary.
Facilities staff maintain equipment labels, circuit maps and room assignments. Temporary changes carry dates and are removed when work ends. The prior approved layout stays in the facilities archive.

## 2. People and responsibilities

Roughly 140 staff are based at Ashcombe. Most of them, about 120, are researchers. A group of eight vault administrators operates the cluster and the parameter repository. Twelve people form the security team, which runs the security monitoring desk, access control and investigations. A further twenty engineers look after hardware and software.

Every new member of staff goes through enhanced vetting, a process that can last as long as three months. While it is under way, new joiners work in the corporate zone only.

{{C02}} {{C03}}

{{C01}}

{{C05}}

{{C06}}

{{C04}}

The outputs of research evaluations contain binary artefacts, for example activation dumps and fine-tuned adapter files.
All staff receive an annual site briefing as well as training for their role. A roster lists people assigned to restricted-zone, security and supplier duties.
Access requests, approvals and implementation are separated across staff roles. Personnel changes appear in team rosters and access-review reports.

## 3. Supply chain and vendors

Accelerator servers, storage servers, networking gear, commercial software and security services all come from external suppliers. For corporate-zone systems, staff authenticate through a commercial single sign-on service that the vendor hosts in its own cloud.

{{C11}}

{{C07}}

{{C12}}

{{C09}}

{{C08}}

{{C10}}
The supplier register records each company's service scope, supported equipment, contract owner and subcontractors. Procurement checks cover support end dates and replacement arrangements.
Supplier documents received with equipment remain linked to the receiving record. The equipment owner answers product or component questions before installation.
Supplier work is booked in advance and listed on the daily access sheet. Supplier tools and cases are counted on entry and exit.

## 4. Network design

Apart from the outbound transfer channel described below, the restricted zone is air-gapped, with no network connection to the corporate zone or to the internet. The corporate zone runs a normal office network that can reach the internet.

The only way for software and data to enter the restricted zone is the import kiosk, located in the airlock, where removable media are checked for malware before anything is copied in.

{{C19}}

Evaluation results that have been approved are sent out of the restricted zone to the corporate zone over the outbound transfer channel, and researchers write their reports from them there. {{C24}}
Network drawings identify all boundary equipment and administrative accounts. Any connection unused in normal work remains disabled in configuration. Configuration exports are kept for quarterly network reviews.
The import kiosk keeps a scan receipt for every media item and software package. Transfer logs name the source, destination, administrator and time.

## 5. Servers and hardware

Inside the vault room are accelerator servers on their own high-speed fabric, together with a parameter repository made of NVMe storage servers. {{C20}}

{{C21}}

{{C22}}

{{C23}}

Servers that fail are never fixed on site. Their drives are removed for the destruction process, and the manufacturer sends a refurbished unit as a replacement under its warranty scheme.
Every accelerator and storage node has an asset tag in the hardware inventory. Inventory data includes serial number, firmware revision and rack position.
The cluster network separates training traffic from control traffic by virtual network. Switches in the vault room are configuration-managed, and spare units sit in a locked equipment room.

## 6. Model parameters, software and accounts

Model parameter files live in the parameter repository. The repository's NVMe drives encrypt data at rest using their own built-in self-encryption. An orchestration service, running on each cluster node, schedules training and evaluation jobs.

{{C29}}

{{C28}}

{{C30}} {{C25}}

{{C26}} The admin activity log captures administrative actions on restricted-zone systems, such as logins, permission changes and configuration changes.

{{C27}}
The orchestration service checks submitted jobs against an allowlist of approved training profiles. Jobs receive submitted data and model directories in read-only mode when a profile does not need modification.
Administrative changes to cluster systems go into the admin activity log. Operators use named accounts rather than shared credentials during planned maintenance.
Software builds are made on a separate build system and copied to the import kiosk as signed packages. The staging cluster uses representative accelerator hardware and non-production model data.

## 7. Building layout

Ashcombe is one two-storey building inside a fenced campus. Vehicles come in through a gate with a guard house and retractable barriers. The building has two zones. The corporate zone contains reception, offices, meeting rooms, the canteen and the network management room. The restricted zone contains the vault room, where the compute cluster and the parameter repository are housed, along with the security monitoring desk and a room of restricted-zone workstations. To go from the corporate zone to the restricted zone, staff use an airlock that needs both a badge and a PIN.

Large equipment such as racks uses a delivery route at the back of the building. The restricted zone includes the vault room, the plant room and the rear passage.

{{C18}}

Overnight, two contract guards patrol the building. Their route covers the perimeter, public areas and restricted-zone corridors.

## 8. Physical protections

{{C16}} {{C15}}

{{C14}} {{C13}}

{{C17}} Door alarms go to the security monitoring desk, which is staffed at all hours.
Visitor records are checked against reception badges when each visit ends. Physical access cards carry an expiry date, and returning a badge closes the visitor record.
The security monitoring desk reviews door, alarm and camera reports each shift. Test entries and maintenance visits are identified in the shift log.

## 9. Day-to-day operations

The network management desk is located in the network management room. The network team uses it to administer boundary appliances and complete approved change work.

If the cluster fails out of hours, the engineer on the duty roster may request emergency elevation that grants vault-administrator rights for the duration of the incident. The duty security officer approves the elevation request through the normal out-of-hours process.

Drives taken out of service from the parameter repository are kept in a locked destruction bin in the goods-in room and later collected for disposal.
Racks arrive through the delivery entrance and move along the rear passage to the vault room.

The security team handles security incidents according to a written response plan that is rehearsed twice a year. Scheduled maintenance is recorded and approved before implementation.
The network team maintains a firewall-rule inventory and documents changes before implementation. The operations team checks every export and maintenance record against the weekly activity report.
The security team reviews access, alarm and audit reports monthly. Exceptions record an owner and a review date. Quarterly exercises cover power loss, network faults and physical-alarm response.
The duty log identifies the staff member responsible for each overnight or weekend change. Work left unfinished at shift end is noted for the next handover. Contractors confirm departure time with reception.
