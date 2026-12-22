Source: FHIR R5 Specification: Index - HL7 International
URL: https://hl7.org/fhir/R5/index.html
﻿
Index - FHIR v5.0.0
Release 5
FHIR
Home
Getting Started
Documentation
Data Types
Resource Types
Terminologies
Artifacts
Extensions
Operations
Patterns
Profiles
Search Parameters
Artifact Registry
Implementation Guides
Home
This page is part of the FHIR Specification (v5.0.0: R5 - STU). This is the current published version in it's permanent home (it will always be available at this URL). For a full list of available versions, see the Directory of published versions . Page versions: R5 R4B R4 R3 R2
0 Welcome to FHIR®
FHIR is a standard for health care data exchange, published by HL7®.
First time here?
See the executive summary, the developer's introduction, clinical introduction, patient introduction, or architect's introduction, and then the FHIR overview & how FHIR versions work. See also the open license (CC0) (and don't miss the full Table of Contents and the Community Credits or you can search this specification).
Level 1 Basic framework on which the specification is built
Foundation
Base Documentation, XML, JSON, RDF, Datatypes, Extensions
Level 2 Supporting implementation and binding to external specifications
Implementer Support
Downloads,
Version Mgmt,
Use Cases,
Testing
Security & Privacy
Security,
Consent,
Provenance,
AuditEvent
Conformance
StructureDefinition,
CapabilityStatement,
ImplementationGuide,
Profiling
Terminology
CodeSystem,
ValueSet,
ConceptMap,
Terminology Svc
Exchange
REST API + Search
Documents
Messaging
Services
Databases
Subscriptions
Level 3 Linking to real-world concepts in the healthcare system
Administration
Patient, Practitioner, CareTeam, Device, Organization, Location, Healthcare Service
Level 4 Record-keeping and Data Exchange for the healthcare process
Clinical
Allergy, Problem, Procedure, CarePlan/Goal, Family History, RiskAssessment, etc.
Diagnostics
Observation, Report, Specimen, ImagingStudy, Genomics, etc.
Medications
Medication,
Request, Dispense,
Administration,
Statement,
Immunization, etc.
Workflow
Introduction + Task, Appointment, Schedule, Referral, PlanDefinition, etc.
Financial
Claim, Account,
Invoice, ChargeItem,
Coverage + Eligibility
Request & Response, ExplanationOfBenefit, etc.
Level 5 Providing the ability to reason about the healthcare process
Clinical Reasoning
Library, PlanDefinition & GuidanceResponse, Measure/MeasureReport, etc.
Medication Definition
Medicinal, Packaged & Administrable product definitions, Regulated Authorization, etc.
External Links:
|  |  |  |
| --- | --- | --- |
| Implementation Guides  Specifications based on the FHIR standard   * Curated list of Implementation Guides * All publicly available FHIR specification artifacts | FHIR Foundation  Enabling health interoperability through FHIR   * FHIR Chat  + Community Forum * Public Test Servers & Software * Blogs that cover FHIR * FHIR Confluence (working & internal documentation) | Translations  Note that translations are not always up to date   * Russian * Chinese * Japanese |
Note: This specification requires a browser that is SVG compatible (Microsoft Internet Explorer 10+/Edge, Firefox 3.0+, Chrome, or Safari), and uses the browser's session storage to remember which tabs are active.
FHIR ®© HL7.org 2011+. FHIR R5 hl7.fhir.core#5.0.0 generated on Sun, Mar 26, 2023 15:26+1100.
Links: Search  | Version History | Contents | Glossary | QA | Compare to R4  | Compare to R4B  | | Propose a change
--------------------------------------------------------------------------------

--------------------------------------------------------------------------------
Source: FHIR R5 Resource List - HL7 International
URL: https://hl7.org/fhir/R5/resourcelist.html
﻿
Resourcelist - FHIR v5.0.0
Release 5
FHIR
Home
Getting Started
Documentation
Data Types
Resource Types
Terminologies
Artifacts
Extensions
Operations
Patterns
Profiles
Search Parameters
Artifact Registry
Implementation Guides
Table of Contents
Resources
This page is part of the FHIR Specification (v5.0.0: R5 - STU). This is the current published version in it's permanent home (it will always be available at this URL). For a full list of available versions, see the Directory of published versions . Page versions: R5 R4B R4 R3 R2
1.1 Resource Index
|  |  |  |
| --- | --- | --- |
| FHIR Infrastructure  Work Group | Maturity Level: N/A | Standards Status: Informative |
Types Framework Cross Reference: Base Types | Datatypes | Resources | Patterns
This page is provided to help find what you are looking for quickly - there are 157 resources. There is also a more detailed classification, ontology, and description. For background to the layout on the layers in this page, see the Architect's Overview, and Security Category Considerations. See also the abstract Base Resources Resource and DomainResource.
Categorized
Alphabetical
R2 Layout
By Maturity
Security Category
By Standards Status
By Work Group
|  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- |
| Foundation | Conformance | Terminology | Security | Documents | Other |
| * CapabilityStatement N * StructureDefinition N * ImplementationGuide 4 * SearchParameter 5 * MessageDefinition 1 * OperationDefinition N * CompartmentDefinition 3 * StructureMap 4 * GraphDefinition 2 | * CodeSystem N * ValueSet N * ConceptMap 3 * NamingSystem 4 * TerminologyCapabilities 1 | * Provenance 4 * AuditEvent 4 * Permission 0 * Consent 2 | * Composition 4 * DocumentReference 4 | * Basic 3 * Binary N * Bundle N * Linkage 0 * MessageHeader 4 * OperationOutcome N * Parameters N * Subscription 3 * SubscriptionStatus 2 * SubscriptionTopic 2 |  |
|  |  |  |  |  |  |
| Base | Individuals | Entities #1 | Entities #2 | Workflow | Management |
| * Patient N * Practitioner 5 * PractitionerRole 4 * RelatedPerson 5 * Person 4 * Group 3 | * Organization 5 * OrganizationAffiliation 1 * HealthcareService 4 * Endpoint 2 * Location 5 | * Substance 2 * BiologicallyDerivedProduct 2 * Device 2 * DeviceMetric 1 * NutritionProduct 1 | * Task 3 * Transport 1 * Appointment 3 * AppointmentResponse 3 * Schedule 3 * Slot 3 * VerificationResult 1 | * Encounter 4 * EncounterHistory 0 * EpisodeOfCare 2 * Flag 1 * List 4 * Library 4 |  |
|  |  |  |  |  |  |
| Clinical | Summary | Diagnostics | Medications | Care Provision | Request & Response |
| * AllergyIntolerance 3 * AdverseEvent 2 * Condition (Problem) 5 * Procedure 4 * FamilyMemberHistory 2 * ClinicalImpression 1 * DetectedIssue 2 | * Observation N * DocumentReference 4 * DiagnosticReport 3 * Specimen 2 * BodyStructure 1 * ImagingSelection 1 * ImagingStudy 4 * QuestionnaireResponse 5 * MolecularSequence 1 * GenomicStudy 0 | * MedicationRequest 4 * MedicationAdministration 2 * MedicationDispense 2 * MedicationStatement 4 * Medication 4 * MedicationKnowledge 1 * Immunization 5 * ImmunizationEvaluation 1 * ImmunizationRecommendation 1 * FormularyItem 0 | * CarePlan 2 * CareTeam 2 * Goal 2 * ServiceRequest 4 * NutritionOrder 2 * NutritionIntake 1 * VisionPrescription 3 * RiskAssessment 2 * RequestOrchestration 4 | * Communication 2 * CommunicationRequest 2 * DeviceRequest 1 * DeviceDispense 0 * DeviceAssociation 0 * DeviceUsage 1 * BiologicallyDerivedProductDispense 0 * GuidanceResponse 2 * SupplyRequest 1 * SupplyDelivery 1 * InventoryItem 0 * InventoryReport 0 |  |
|  |  |  |  |  |  |
| Financial | Support | Billing | Payment | General |  |
| * Coverage 4 * CoverageEligibilityRequest 4 * CoverageEligibilityResponse 4 * EnrollmentRequest 0 * EnrollmentResponse 0 | * Claim 2 * ClaimResponse 2 * Invoice 0 | * PaymentNotice 4 * PaymentReconciliation 4 | * Account 2 * ChargeItem 1 * ChargeItemDefinition 1 * Contract 1 * ExplanationOfBenefit 2 * InsurancePlan 0 |  |  |
|  |  |  |  |  |  |
| Specialized | Public Health & Research | Definitional Artifacts | Evidence-Based Medicine | Quality Reporting & Testing | Medication Definition |
| * ResearchStudy 0 * ResearchSubject 0 | * ActivityDefinition 4 * ConditionDefinition 0 * DeviceDefinition 1 * EventDefinition 0 * ObservationDefinition 1 * PlanDefinition 4 * Questionnaire 5 * SpecimenDefinition 1 * ExampleScenario 1 * ActorDefinition 1 * Requirements 1 | * ArtifactAssessment 1 * Citation 1 * Evidence 1 * EvidenceReport 0 * EvidenceVariable 1 | * Measure 4 * MeasureReport 4 * TestPlan 0 * TestScript 4 * TestReport 1 | * MedicinalProductDefinition 3 * PackagedProductDefinition 2 * AdministrableProductDefinition 2 * ManufacturedItemDefinition 2 * Ingredient 2 * ClinicalUseDefinition 2 * RegulatedAuthorization 2 * SubstanceDefinition 1 * SubstanceNucleicAcid 0 * SubstancePolymer 0 * SubstanceProtein 0 * SubstanceReferenceInformation 0 * SubstanceSourceMaterial 0 |  |
|  |  |  |  |  |  |
|  |  |  |  |
| --- | --- | --- | --- |
| Alphabetical |  |  |  |
| A-C:   * Account 2 * ActivityDefinition 4 * ActorDefinition 1 * AdministrableProductDefinition 2 * AdverseEvent 2 * AllergyIntolerance 3 * Appointment 3 * AppointmentResponse 3 * ArtifactAssessment 1 * AuditEvent 4 * Basic 3 * Binary N * BiologicallyDerivedProduct 2 * BiologicallyDerivedProductDispense 0 * BodyStructure 1 * Bundle N * CapabilityStatement N * CarePlan 2 * CareTeam 2 * ChargeItem 1 * ChargeItemDefinition 1 * Citation 1 * Claim 2 * ClaimResponse 2 * ClinicalImpression 1 * ClinicalUseDefinition 2 * CodeSystem N * Communication 2 * CommunicationRequest 2 * CompartmentDefinition 3 * Composition 4 * ConceptMap 3 * Condition (aka Problem) 5 * ConditionDefinition 0 * Consent 2 * Contract 1 * Coverage 4 * CoverageEligibilityRequest 4 * CoverageEligibilityResponse 4 | D-I:   * DetectedIssue 2 * Device 2 * DeviceAssociation 0 * DeviceDefinition 1 * DeviceDispense 0 * DeviceMetric 1 * DeviceRequest 1 * DeviceUsage 1 * DiagnosticReport 3 * DocumentReference 4 * Encounter 4 * EncounterHistory 0 * Endpoint 2 * EnrollmentRequest 0 * EnrollmentResponse 0 * EpisodeOfCare 2 * EventDefinition 0 * Evidence 1 * EvidenceReport 0 * EvidenceVariable 1 * ExampleScenario 1 * ExplanationOfBenefit 2 * FamilyMemberHistory 2 * Flag 1 * FormularyItem 0 * GenomicStudy 0 * Goal 2 * GraphDefinition 2 * Group 3 * GuidanceResponse 2 * HealthcareService 4 * ImagingSelection 1 * ImagingStudy 4 * Immunization 5 * ImmunizationEvaluation 1 * ImmunizationRecommendation 1 * ImplementationGuide 4 * Ingredient 2 * InsurancePlan 0 * InventoryItem 0 * InventoryReport 0 * Invoice 0 | L-P:   * Library 4 * Linkage 0 * List 4 * Location 5 * ManufacturedItemDefinition 2 * Measure 4 * MeasureReport 4 * Medication 4 * MedicationAdministration 2 * MedicationDispense 2 * MedicationKnowledge 1 * MedicationRequest 4 * MedicationStatement 4 * MedicinalProductDefinition 3 * MessageDefinition 1 * MessageHeader 4 * MolecularSequence 1 * NamingSystem 4 * NutritionIntake 1 * NutritionOrder 2 * NutritionProduct 1 * Observation N * ObservationDefinition 1 * OperationDefinition N * OperationOutcome N * Organization 5 * OrganizationAffiliation 1 * PackagedProductDefinition 2 * Parameters N * Patient N * PaymentNotice 4 * PaymentReconciliation 4 * Permission 0 * Person 4 * PlanDefinition 4 * Practitioner 5 * PractitionerRole 4 * Procedure 4 * Provenance 4 | Q-Z:   * Questionnaire 5 * QuestionnaireResponse 5 * RegulatedAuthorization 2 * RelatedPerson 5 * RequestOrchestration 4 * Requirements 1 * ResearchStudy 0 * ResearchSubject 0 * RiskAssessment 2 * Schedule 3 * SearchParameter 5 * ServiceRequest 4 * Slot 3 * Specimen 2 * SpecimenDefinition 1 * StructureDefinition N * StructureMap 4 * Subscription 3 * SubscriptionStatus 2 * SubscriptionTopic 2 * Substance 2 * SubstanceDefinition 1 * SubstanceNucleicAcid 0 * SubstancePolymer 0 * SubstanceProtein 0 * SubstanceReferenceInformation 0 * SubstanceSourceMaterial 0 * SupplyDelivery 1 * SupplyRequest 1 * Task 3 * TerminologyCapabilities 1 * TestPlan 0 * TestReport 1 * TestScript 4 * Transport 1 * ValueSet N * VerificationResult 1 * VisionPrescription 3 |
|  |  |  |  |
| --- | --- | --- | --- |
| Clinical |  |  |  |
| General:   * AllergyIntolerance 3 * Condition (Problem) 5 * Procedure 4 * ClinicalImpression 1 * FamilyMemberHistory 2 * RiskAssessment 2 * DetectedIssue 2 | Care Provision:   * CarePlan 2 * Goal 2 * ServiceRequest 4 * NutritionOrder 2 * NutritionIntake 1 * VisionPrescription 3 | Medication & Immunization:   * Medication 4 * MedicationKnowledge 1 * MedicationRequest 4 * MedicationAdministration 2 * MedicationDispense 2 * MedicationStatement 4 * Immunization 5 * ImmunizationEvaluation 1 * ImmunizationRecommendation 1 | Diagnostics:   * Observation N * DocumentReference 4 * DiagnosticReport 3 * ServiceRequest 4 * Specimen 2 * BodyStructure 1 * ImagingSelection 1 * ImagingStudy 4 * GenomicStudy 0 |
| Identification |  |  |  |
| Individuals:   * Patient N * Practitioner 5 * RelatedPerson 5 | Groups:   * Organization 5 * HealthcareService 4 * Group 3 | Entities:   * Location 5 * Substance 2 * BiologicallyDerivedProduct 2 * Person 4 * Contract 1 | Devices:   * Device 2 * DeviceDefinition 1 * DeviceMetric 1 |
| Workflow |  |  |  |
| Patient Management:   * Encounter 4 * EncounterHistory 0 * EpisodeOfCare 2 * Communication 2 * Flag 1 | Scheduling:   * Appointment 3 * AppointmentResponse 3 * Schedule 3 * Slot 3 | Workflow #1:   * Task 3 * Task 1 * CommunicationRequest 2 * DeviceRequest 1 * DeviceDispense 0 * DeviceUsage 1 | Workflow #2:   * SupplyRequest 1 * SupplyDelivery 1 |
| Infrastructure |  |  |  |
| Information Tracking:   * Questionnaire 5 * QuestionnaireResponse 5 * Provenance 4 * AuditEvent 4 * Permission 0 | Documents & Lists:   * Composition 4 * DocumentReference 4 * List 4 | Structure:   * Binary N * Bundle N * Basic 3 | Exchange:   * MessageHeader 4 * OperationOutcome N * Parameters N * Subscription 3 * SubscriptionStatus 2 * SubscriptionTopic 2 |
| Conformance |  |  |  |
| Terminology:   * ValueSet N * ConceptMap 3 * NamingSystem 4 | Content:   * StructureDefinition N | Operations Control:   * CapabilityStatement N * OperationDefinition N * SearchParameter 5 | Misc:   * ImplementationGuide 4 * ExampleScenario 1 * TestPlan 0 * TestScript 4 |
| Financial |  |  |  |
| Support:   * Coverage 4 * CoverageEligibilityRequest 4 * CoverageEligibilityResponse 4 * EnrollmentRequest 0 * EnrollmentResponse 0 | Billing:   * Claim 2 * ClaimResponse 2 * Invoice 0 | Payment:   * PaymentNotice 4 * PaymentReconciliation 4 | Other:   * ChargeItem 1 * ChargeItemDefinition 1 * ExplanationOfBenefit 2 |
Level 5
Binary N
Bundle N
CanonicalResource N
CapabilityStatement N
CodeSystem N
Condition
DomainResource N
Immunization
Location
MetadataResource N
Observation N
OperationDefinition N
OperationOutcome N
Organization
Parameters N
Patient N
Practitioner
Questionnaire
QuestionnaireResponse
RelatedPerson
Resource N
SearchParameter
StructureDefinition N
ValueSet N
Level 4
ActivityDefinition
AuditEvent
Composition
Coverage
CoverageEligibilityRequest
CoverageEligibilityResponse
DocumentReference
Encounter
HealthcareService
ImagingStudy
ImplementationGuide
Library
List
Measure
MeasureReport
Medication
MedicationRequest
[MedicationStatement](medicationstatement.html "A record of a medication that is being consumed by a patient.   A MedicationStatement may indicate that the patient may be taking the medication now or has taken the medication in the past or will be taking the medication in the future.  The source of this information can be the patient, significant other (such as a family member or spouse), or a clinician.  A common scenario where this information is captured is during the history taking process during a patient visit or stay.   The medication information may come from sources such as the patient's memory, from a prescription bottle,  or from a list of medications the patient, clinician or other party maintains.
The primary difference between a medicationstatement and a medicationadministration is that the medication administration has complete administration information and is based on actual administration information from the person who administered the medication.  A medicationstatement is often, if not always, less specific.  There is no required date/time when the medication was administered, in fact we only know that a source has reported the patient is taking this medication, where details such as time, quantity, or rate or even medication product may be incomplete or missing or less precise.  As stated earlier, the Medication Statement information may come from the patient's memory, from a prescription bottle or from a list of medications the patient, clinician or other party maintains.  Medication administration is more formal and is not missing detailed information.")
MessageHeader
NamingSystem
PaymentNotice
PaymentReconciliation
Person
PlanDefinition
PractitionerRole
Procedure
Provenance
RequestOrchestration
ServiceRequest
StructureMap
TestScript
Level 3
AllergyIntolerance
Appointment
AppointmentResponse
Basic
CompartmentDefinition
ConceptMap
DiagnosticReport
Group
MedicinalProductDefinition
Schedule
Slot
Subscription
Task
VisionPrescription
Level 2
Account
AdministrableProductDefinition
AdverseEvent
BiologicallyDerivedProduct
CarePlan
CareTeam
Claim
ClaimResponse
ClinicalUseDefinition
Communication
CommunicationRequest
Consent
DetectedIssue
Device
Endpoint
EpisodeOfCare
ExplanationOfBenefit
FamilyMemberHistory
Goal
GraphDefinition
GuidanceResponse
Ingredient
ManufacturedItemDefinition
MedicationAdministration
MedicationDispense
NutritionOrder U
PackagedProductDefinition
RegulatedAuthorization
RiskAssessment
Specimen
SubscriptionStatus
SubscriptionTopic
Substance
Level 1
ActorDefinition U
ArtifactAssessment
BodyStructure
ChargeItem
ChargeItemDefinition
Citation
ClinicalImpression
Contract
DeviceDefinition
DeviceMetric
DeviceRequest
DeviceUsage
Evidence
EvidenceVariable
ExampleScenario
Flag
ImagingSelection
ImmunizationEvaluation
ImmunizationRecommendation
MedicationKnowledge
MessageDefinition
MolecularSequence
NutritionIntake U
NutritionProduct U
ObservationDefinition
OrganizationAffiliation
Requirements U
SpecimenDefinition
SubstanceDefinition
SupplyDelivery
SupplyRequest
TerminologyCapabilities
TestReport
Transport U
VerificationResult
Level 0
BiologicallyDerivedProductDispense
ConditionDefinition U
DeviceAssociation
DeviceDispense
EncounterHistory U
EnrollmentRequest
EnrollmentResponse
EventDefinition
EvidenceReport
FormularyItem U
GenomicStudy
InsurancePlan
InventoryItem U
InventoryReport U
Invoice
Linkage
Permission
ResearchStudy
ResearchSubject
SubstanceNucleicAcid U
SubstancePolymer U
SubstanceProtein U
SubstanceReferenceInformation U
SubstanceSourceMaterial U
TestPlan U
U: These resources are not yet formally approved, and their scope may change
Anonymous
ActivityDefinition
ActorDefinition
AdministrableProductDefinition
CapabilityStatement N
ClinicalUseDefinition
CodeSystem N
CompartmentDefinition
ConceptMap
ConditionDefinition
DeviceDefinition
DeviceMetric
EventDefinition
ExampleScenario
GraphDefinition
ImplementationGuide
Ingredient
Library
ManufacturedItemDefinition
Measure
MedicinalProductDefinition
MessageDefinition
NamingSystem
OperationDefinition N
PackagedProductDefinition
RegulatedAuthorization
Requirements
SearchParameter
SpecimenDefinition
StructureDefinition N
StructureMap
SubstanceDefinition
SubstanceNucleicAcid
SubstancePolymer
SubstanceProtein
SubstanceReferenceInformation
SubstanceSourceMaterial
TerminologyCapabilities
TestScript
ValueSet N
Business
BiologicallyDerivedProductDispense
ChargeItemDefinition
Citation
Device
DeviceAssociation
DeviceDispense
Endpoint
Evidence
EvidenceReport
EvidenceVariable
FormularyItem
Group
HealthcareService
InsurancePlan
InventoryItem
InventoryReport
Location
MeasureReport
Medication
MedicationKnowledge
NutritionProduct
ObservationDefinition
Organization
OrganizationAffiliation
PlanDefinition
Questionnaire
RequestOrchestration
ResearchStudy
Schedule
Slot
Subscription
SubscriptionStatus
SubscriptionTopic
Substance
TestPlan
TestReport
VerificationResult
Individual
Practitioner
PractitionerRole
Patient
Account
AdverseEvent
AllergyIntolerance
Appointment
AppointmentResponse
BiologicallyDerivedProduct
BodyStructure
CarePlan
CareTeam
ChargeItem
Claim
ClaimResponse
ClinicalImpression
Communication
CommunicationRequest
Condition
Consent
Contract
Coverage
CoverageEligibilityRequest
CoverageEligibilityResponse
DetectedIssue
DeviceRequest
DeviceUsage
DiagnosticReport
Encounter
EncounterHistory
EnrollmentRequest
EnrollmentResponse
EpisodeOfCare
ExplanationOfBenefit
FamilyMemberHistory
Flag
GenomicStudy
Goal
GuidanceResponse
ImagingSelection
ImagingStudy
Immunization
ImmunizationEvaluation
ImmunizationRecommendation
Invoice
Linkage
MedicationAdministration
MedicationDispense
MedicationRequest
[MedicationStatement](medicationstatement.html "A record of a medication that is being consumed by a patient.   A MedicationStatement may indicate that the patient may be taking the medication now or has taken the medication in the past or will be taking the medication in the future.  The source of this information can be the patient, significant other (such as a family member or spouse), or a clinician.  A common scenario where this information is captured is during the history taking process during a patient visit or stay.   The medication information may come from sources such as the patient's memory, from a prescription bottle,  or from a list of medications the patient, clinician or other party maintains.
The primary difference between a medicationstatement and a medicationadministration is that the medication administration has complete administration information and is based on actual administration information from the person who administered the medication.  A medicationstatement is often, if not always, less specific.  There is no required date/time when the medication was administered, in fact we only know that a source has reported the patient is taking this medication, where details such as time, quantity, or rate or even medication product may be incomplete or missing or less precise.  As stated earlier, the Medication Statement information may come from the patient's memory, from a prescription bottle or from a list of medications the patient, clinician or other party maintains.  Medication administration is more formal and is not missing detailed information.")
MolecularSequence
NutritionIntake
NutritionOrder
Observation N
Patient N
PaymentNotice
PaymentReconciliation
Person
Procedure
QuestionnaireResponse
RelatedPerson
ResearchSubject
RiskAssessment
ServiceRequest
Specimen
SupplyDelivery
SupplyRequest
Transport
VisionPrescription
Not Classified
ArtifactAssessment
AuditEvent
Basic
Binary N
Bundle N
Composition
DocumentReference
List
MessageHeader
Permission
Provenance
Task
Not Applicable
Normative
Binary N
Bundle N
CanonicalResource N
CapabilityStatement N
CodeSystem N
DomainResource N
MetadataResource N
Observation N
OperationDefinition N
OperationOutcome N
Parameters N
Patient N
Resource N
StructureDefinition N
ValueSet N
Trial Use
Account
ActivityDefinition
ActorDefinition U
AdministrableProductDefinition
AdverseEvent
AllergyIntolerance
Appointment
AppointmentResponse
ArtifactAssessment
AuditEvent
Basic
BiologicallyDerivedProduct
BodyStructure
CarePlan
CareTeam
ChargeItem
ChargeItemDefinition
Citation
Claim
ClaimResponse
ClinicalImpression
ClinicalUseDefinition
Communication
CommunicationRequest
CompartmentDefinition
Composition
ConceptMap
Condition
ConditionDefinition U
Consent
Contract
Coverage
CoverageEligibilityRequest
CoverageEligibilityResponse
DetectedIssue
Device
DeviceDefinition
DeviceDispense
DeviceMetric
DeviceRequest
DeviceUsage
DiagnosticReport
DocumentReference
Encounter
EncounterHistory U
Endpoint
EnrollmentRequest
EnrollmentResponse
EpisodeOfCare
EventDefinition
Evidence
EvidenceReport
EvidenceVariable
ExampleScenario
ExplanationOfBenefit
FamilyMemberHistory
Flag
FormularyItem U
GenomicStudy
Goal
GraphDefinition
Group
GuidanceResponse
HealthcareService
ImagingSelection
ImagingStudy
Immunization
ImmunizationEvaluation
ImmunizationRecommendation
ImplementationGuide
Ingredient
InsurancePlan
InventoryReport U
Invoice
Library
Linkage
List
Location
ManufacturedItemDefinition
Measure
MeasureReport
Medication
MedicationAdministration
MedicationDispense
MedicationKnowledge
MedicationRequest
[MedicationStatement](medicationstatement.html "A record of a medication that is being consumed by a patient.   A MedicationStatement may indicate that the patient may be taking the medication now or has taken the medication in the past or will be taking the medication in the future.  The source of this information can be the patient, significant other (such as a family member or spouse), or a clinician.  A common scenario where this information is captured is during the history taking process during a patient visit or stay.   The medication information may come from sources such as the patient's memory, from a prescription bottle,  or from a list of medications the patient, clinician or other party maintains.
The primary difference between a medicationstatement and a medicationadministration is that the medication administration has complete administration information and is based on actual administration information from the person who administered the medication.  A medicationstatement is often, if not always, less specific.  There is no required date/time when the medication was administered, in fact we only know that a source has reported the patient is taking this medication, where details such as time, quantity, or rate or even medication product may be incomplete or missing or less precise.  As stated earlier, the Medication Statement information may come from the patient's memory, from a prescription bottle or from a list of medications the patient, clinician or other party maintains.  Medication administration is more formal and is not missing detailed information.")
MedicinalProductDefinition
MessageDefinition
MessageHeader
MolecularSequence
NamingSystem
NutritionIntake U
NutritionOrder U
NutritionProduct U
ObservationDefinition
Organization
OrganizationAffiliation
PackagedProductDefinition
PaymentNotice
PaymentReconciliation
Permission
Person
PlanDefinition
Practitioner
PractitionerRole
Procedure
Provenance
Questionnaire
QuestionnaireResponse
RegulatedAuthorization
RelatedPerson
RequestOrchestration
Requirements U
ResearchStudy
ResearchSubject
RiskAssessment
Schedule
SearchParameter
ServiceRequest
Slot
Specimen
SpecimenDefinition
StructureMap
Subscription
SubscriptionStatus
SubscriptionTopic
Substance
SubstanceDefinition
SubstanceNucleicAcid U
SubstancePolymer U
SubstanceProtein U
SubstanceReferenceInformation U
SubstanceSourceMaterial U
SupplyDelivery
SupplyRequest
Task
TerminologyCapabilities
TestReport
TestScript
Transport U
VerificationResult
VisionPrescription
Draft
BiologicallyDerivedProductDispense
DeviceAssociation
InventoryItem U
TestPlan U
U: These resources are not yet formally approved, and their scope may change
Biomedical Research and Regulation
[AdministrableProductDefinition  2](administrableproductdefinition.html "A medicinal product in the final form which is suitable for administering to a patient (after any mixing of multiple components, dissolution etc. has been performed).")
[ClinicalUseDefinition  2](clinicalusedefinition.html "A single issue - either an indication, contraindication, interaction or an undesirable effect for a medicinal product, medication, device or procedure.")
[Ingredient  2](ingredient.html "An ingredient of a manufactured item or pharmaceutical product.")
[ManufacturedItemDefinition  2](manufactureditemdefinition.html "The definition and characteristics of a medicinal manufactured item, such as a tablet or capsule, as contained in a packaged medicinal product.")
[MedicinalProductDefinition  3](medicinalproductdefinition.html "Detailed definition of a medicinal product, typically for uses other than direct patient care (e.g. regulatory use, drug catalogs, to support prescribing, adverse events management etc.).")
[PackagedProductDefinition  2](packagedproductdefinition.html "A medically related item or items, in a container or package.")
[RegulatedAuthorization  2](regulatedauthorization.html "Regulatory approval, clearance or licencing related to a regulated product, treatment, facility or activity that is cited in a guidance, regulation, rule or legislative act. An example is Market Authorization relating to a Medicinal Product.")
[ResearchStudy  0](researchstudy.html "A scientific study of nature that sometimes includes processes involved in health and disease. For example, clinical trials are research studies that involve people. These studies may be related to new ways to screen, prevent, diagnose, and treat disease. They may also study certain outcomes and certain groups of people by looking at data collected in the past or future.")
[ResearchSubject  0](researchsubject.html "A ResearchSubject is a participant or object which is the recipient of investigative activities in a research study.")
[Substance  2](substance.html "A homogeneous material with a definite composition.")
[SubstanceDefinition  1](substancedefinition.html "The detailed description of a substance, typically at a level beyond what is used for prescribing.")
[SubstanceNucleicAcid  0](substancenucleicacid.html "Nucleic acids are defined by three distinct elements: the base, sugar and linkage. Individual substance/moiety IDs will be created for each of these elements. The nucleotide sequence will be always entered in the 5’-3’ direction.")
[SubstancePolymer  0](substancepolymer.html "Properties of a substance specific to it being a polymer.")
[SubstanceProtein  0](substanceprotein.html "A SubstanceProtein is defined as a single unit of a linear amino acid sequence, or a combination of subunits that are either covalently linked or have a defined invariant stoichiometric relationship. This includes all synthetic, recombinant and purified SubstanceProteins of defined sequence, whether the use is therapeutic or prophylactic. This set of elements will be used to describe albumins, coagulation factors, cytokines, growth factors, peptide/SubstanceProtein hormones, enzymes, toxins, toxoids, recombinant vaccines, and immunomodulators.")
[SubstanceReferenceInformation  0](substancereferenceinformation.html "Todo.")
[SubstanceSourceMaterial  0](substancesourcematerial.html "Source material shall capture information on the taxonomic and anatomical origins as well as the fraction of a material that can result in or can be modified to form a substance. This set of data elements shall be used to define polymer substances isolated from biological matrices. Taxonomic and anatomical origins shall be described using a controlled vocabulary as required. This information is captured for naturally derived polymers ( . starch) and structurally diverse substances. For Organisms belonging to the Kingdom Plantae the Substance level defines the fresh material of a single species or infraspecies, the Herbal Drug and the Herbal preparation. For Herbal preparations, the fraction information will be captured at the Substance information level and additional information for herbal extracts will be captured at the Specified Substance Group 1 information level. See for further explanation the Substance Class: Structurally Diverse and the herbal annex.")
Community Based Collaborative Care
[Consent  2](consent.html "A record of a healthcare consumer’s  choices  or choices made on their behalf by a third party, which permits or denies identified recipient(s) or recipient role(s) to perform one or more actions within a given policy context, for specific purposes and periods of time.")
Clinical Decision Support
[ActivityDefinition  4](activitydefinition.html "This resource allows for the definition of some activity to be performed, independent of a particular patient, practitioner, or other performance context.")
[ArtifactAssessment  1](artifactassessment.html "This Resource provides one or more comments, classifiers or ratings about a Resource and supports attribution and rights management metadata for the added content.")
[Citation  1](citation.html "The Citation Resource enables reference to any knowledge artifact for purposes of identification and attribution. The Citation Resource supports existing reference structures and developing publication practices such as versioning, expressing complex contributorship roles, and referencing computable resources.")
[DetectedIssue  2](detectedissue.html "Indicates an actual or potential clinical issue with or between one or more active or proposed clinical actions for a patient; e.g. Drug-drug interaction, Ineffective treatment frequency, Procedure-condition conflict, gaps in care, etc.")
[EventDefinition  0](eventdefinition.html "The EventDefinition resource provides a reusable description of when a particular event can occur.")
[Evidence  1](evidence.html "The Evidence Resource provides a machine-interpretable expression of an evidence concept including the evidence variables (e.g., population, exposures/interventions, comparators, outcomes, measured variables, confounding variables), the statistics, and the certainty of this evidence.")
[EvidenceReport  0](evidencereport.html "The EvidenceReport Resource is a specialized container for a collection of resources and codeable concepts, adapted to support compositions of Evidence, EvidenceVariable, and Citation resources and related concepts.")
[EvidenceVariable  1](evidencevariable.html "The EvidenceVariable resource describes an element that knowledge (Evidence) is about.")
[GuidanceResponse  2](guidanceresponse.html "A guidance response is the formal response to a guidance request, including any output parameters returned by the evaluation, as well as the description of any proposed actions to be taken.")
[Library  4](library.html "The Library resource is a general-purpose container for knowledge asset definitions. It can be used to describe and expose existing knowledge assets such as logic libraries and information model descriptions, as well as to describe a collection of knowledge assets.")
[PlanDefinition  4](plandefinition.html "This resource allows for the definition of various types of plans as a sharable, consumable, and executable artifact. The resource is general enough to support the description of a broad range of clinical and non-clinical artifacts such as clinical decision support rules, order sets, protocols, and drug quality specifications.")
[RequestOrchestration  4](requestorchestration.html "A set of related requests that can be used to capture intended activities that have inter-dependencies such as "give this medication after that one".")
[RiskAssessment  2](riskassessment.html "An assessment of the likely outcome(s) for a patient or other subject as well as the likelihood of each outcome.")
Clinical Genomics
[GenomicStudy  0](genomicstudy.html "A set of analyses performed to analyze and generate genomic data.")
[MolecularSequence  1](molecularsequence.html "Representation of a molecular sequence.")
Clinical Quality Information
[Measure  4](measure.html "The Measure resource provides the definition of a quality measure.")
[MeasureReport  4](measurereport.html "The MeasureReport resource contains the results of the calculation of a measure; and optionally a reference to the resources involved in that calculation.")
Health Care Devices
[DeviceMetric  1](devicemetric.html "Describes a measurement, calculation or setting capability of a device.  The DeviceMetric resource is derived from the ISO/IEEE 11073-10201 Domain Information Model standard, but is more widely applicable. ")
FHIR Infrastructure
[ActorDefinition  1](actordefinition.html "The ActorDefinition resource is used to describe an actor - a human or an application that plays a role in data exchange, and that may have obligations associated with the role the actor plays.")
[Basic  3](basic.html "Basic is used for handling concepts not yet defined in FHIR, narrative-only resources that don't map to an existing resource, and custom resources not appropriate for inclusion in the FHIR specification.")
[Binary N](binary.html "A resource that represents the data of a single raw artifact as digital content accessible in its native format.  A Binary resource can contain any content, whether text, image, pdf, zip archive, etc.")
[Bundle N](bundle.html "A container for a collection of resources.")
[CanonicalResource N](canonicalresource.html "Common Interface declaration for conformance and knowledge artifact resources.")
[CapabilityStatement N](capabilitystatement.html "A Capability Statement documents a set of capabilities (behaviors) of a FHIR Server or Client for a particular version of FHIR that may be used as a statement of actual server functionality or a statement of required or desired server implementation.")
[CompartmentDefinition  3](compartmentdefinition.html "A compartment definition that defines how resources are accessed on a server.")
[DomainResource N](domainresource.html "A resource that includes narrative, extensions, and contained resources.")
[ExampleScenario  1](examplescenario.html "A walkthrough of a workflow showing the interaction between systems and the instances shared, possibly including the evolution of instances over time.")
[GraphDefinition  2](graphdefinition.html "A formal computable definition of a graph of resources - that is, a coherent set of resources that form a graph by following references. The Graph Definition resource defines a set and makes rules about the set.")
[Group  3](group.html "Represents a defined collection of entities that may be discussed or acted upon collectively but which are not expected to act collectively, and are not formally or legally recognized; i.e. a collection of entities that isn't an Organization.")
[ImplementationGuide  4](implementationguide.html "A set of rules of how a particular interoperability or standards problem is solved - typically through the use of FHIR resources. This resource is used to gather all the parts of an implementation guide into a logical whole and to publish a computable definition of all the parts.")
[List  4](list.html "A List is a curated collection of resources, for things such as problem lists, allergy lists, facility list, organization list, etc.")
[MetadataResource N](metadataresource.html "Common Interface declaration for conformance and knowledge artifact resources.")
[OperationDefinition N](operationdefinition.html "A formal computable definition of an operation (on the RESTful interface) or a named query (using the search interaction).")
[OperationOutcome N](operationoutcome.html "A collection of error, warning, or information messages that result from a system action.")
[Parameters N](parameters.html "This resource is used to pass information into and back from an operation (whether invoked directly from REST or within a messaging environment).  It is not persisted or allowed to be referenced by other resources except as described in the definition of the Parameters resource.")
[Questionnaire  5](questionnaire.html "A structured set of questions intended to guide the collection of answers from end-users. Questionnaires provide detailed control over order, presentation, phraseology and grouping to allow coherent, consistent data collection.")
[QuestionnaireResponse  5](questionnaireresponse.html "A structured set of questions and their answers. The questions are ordered and grouped into coherent subsets, corresponding to the structure of the grouping of the questionnaire being responded to.")
[Requirements  1](requirements.html "The Requirements resource is used to describe an actor - a human or an application that plays a role in data exchange, and that may have obligations associated with the role the actor plays.")
[Resource N](resource.html "This is the base resource type for everything.")
[SearchParameter  5](searchparameter.html "A search parameter that defines a named search item that can be used to search/filter on a resource.")
[StructureDefinition N](structuredefinition.html "A definition of a FHIR structure. This resource is used to describe the underlying resources, data types defined in FHIR, and also for describing extensions and constraints on resources and data types.")
[StructureMap  4](structuremap.html "A Map of relationships between 2 structures that can be used to transform data.")
[Subscription  3](subscription.html "The subscription resource describes a particular client's request to be notified about a SubscriptionTopic.")
[SubscriptionStatus  2](subscriptionstatus.html "The SubscriptionStatus resource describes the state of a Subscription during notifications. It is not persisted.")
[SubscriptionTopic  2](subscriptiontopic.html "Describes a stream of resource state changes identified by trigger criteria and annotated with labels useful to filter projections from this topic.")
[TestPlan  0](testplan.html "A plan for executing testing on an artifact or specifications")
[TestReport  1](testreport.html "A summary of information based on the results of executing a TestScript.")
[TestScript  4](testscript.html "A structured set of tests against a FHIR server or client implementation to determine compliance against the FHIR specification.")
Financial Management
[Claim  2](claim.html "A provider issued list of professional services and products which have been provided, or are to be provided, to a patient which is sent to an insurer for reimbursement.")
[ClaimResponse  2](claimresponse.html "This resource provides the adjudication details from the processing of a Claim resource.")
[Contract  1](contract.html "Legally enforceable, formally recorded unilateral or bilateral directive i.e., a policy or agreement.")
[Coverage  4](coverage.html "Financial instrument which may be used to reimburse or pay for health care products and services. Includes both insurance and self-payment.")
[CoverageEligibilityRequest  4](coverageeligibilityrequest.html "The CoverageEligibilityRequest provides patient and insurance coverage information to an insurer for them to respond, in the form of an CoverageEligibilityResponse, with information regarding whether the stated coverage is valid and in-force and optionally to provide the insurance details of the policy.")
[CoverageEligibilityResponse  4](coverageeligibilityresponse.html "This resource provides eligibility and plan details from the processing of an CoverageEligibilityRequest resource.")
[EnrollmentRequest  0](enrollmentrequest.html "This resource provides the insurance enrollment details to the insurer regarding a specified coverage.")
[EnrollmentResponse  0](enrollmentresponse.html "This resource provides enrollment and plan details from the processing of an EnrollmentRequest resource.")
[ExplanationOfBenefit  2](explanationofbenefit.html "This resource provides: the claim details; adjudication details from the processing of a Claim; and optionally account balance information, for informing the subscriber of the benefits provided.")
[Invoice  0](invoice.html "Invoice containing collected ChargeItems from an Account with calculated individual and total price for Billing purpose.")
[PaymentNotice  4](paymentnotice.html "This resource provides the status of the payment for goods and services rendered, and the request and response resource references.")
[PaymentReconciliation  4](paymentreconciliation.html "This resource provides the details including amount of a payment and allocates the payment items being paid.")
Imaging Integration
[ImagingSelection  1](imagingselection.html "A selection of DICOM SOP instances and/or frames within a single Study and Series. This might include additional specifics such as an image region, an Observation UID or a Segmentation Number, allowing linkage to an Observation Resource or transferring this information along with the ImagingStudy Resource.")
[ImagingStudy  4](imagingstudy.html "Representation of the content produced in a DICOM imaging study. A study comprises a set of series, each of which includes a set of Service-Object Pair Instances (SOP Instances - images or other data) acquired or produced in a common context.  A series is of only one modality (e.g. X-ray, CT, MR, ultrasound), but a study may have multiple series of different modalities.")
Infrastructure And Messaging
[MessageDefinition  1](messagedefinition.html "Defines the characteristics of a message that can be shared between systems, including the type of event that initiates the message, the content to be transmitted and what response(s), if any, are permitted.")
[MessageHeader  4](messageheader.html "The header for a message exchange that is either requesting or responding to an action.  The reference(s) that are the subject of the action as well as other information related to the action are typically transmitted in a bundle in which the MessageHeader resource instance is the first resource in the bundle.")
Orders and Observations
[BiologicallyDerivedProduct  2](biologicallyderivedproduct.html "A biological material originating from a biological entity intended to be transplanted or infused into another (possibly the same) biological entity.")
[BiologicallyDerivedProductDispense  0](biologicallyderivedproductdispense.html "A record of dispensation of a biologically derived product.")
[BodyStructure  1](bodystructure.html "Record details about an anatomical structure.  This resource may be used when a coded concept does not provide the necessary detail needed for the use case.")
[Device  2](device.html "This resource describes the properties (regulated, has real time clock, etc.), adminstrative (manufacturer name, model number, serial number, firmware, etc.), and type (knee replacement, blood pressure cuff, MRI, etc.) of a physical unit (these values do not change much within a given module, for example the serail number, manufacturer name, and model number). An actual unit may consist of several modules in a distinct hierarchy and these are represented by multiple Device resources and bound through the 'parent' element.")
[DeviceAssociation  0](deviceassociation.html "A record of association of a device.")
[DeviceDefinition  1](devicedefinition.html "This is a specialized resource that defines the characteristics and capabilities of a device.")
[DeviceDispense  0](devicedispense.html "Indicates that a device is to be or has been dispensed for a named person/patient.  This includes a description of the product (supply) provided and the instructions for using the device.")
[DeviceRequest  1](devicerequest.html "Represents a request a device to be provided to a specific patient. The device may be an implantable device to be subsequently implanted, or an external assistive device, such as a walker, to be delivered and subsequently be used.")
[DeviceUsage  1](deviceusage.html "A record of a device being used by a patient where the record is the result of a report from the patient or a clinician.")
[DiagnosticReport  3](diagnosticreport.html "The findings and interpretation of diagnostic tests performed on patients, groups of patients, products, substances, devices, and locations, and/or specimens derived from these. The report includes clinical context such as requesting provider information, and some mix of atomic results, images, textual and coded interpretations, and formatted representation of diagnostic reports. The report also includes non-clinical context such as batch analysis and stability reporting of products and substances.")
[DocumentReference  4](documentreference.html "A reference to a document of any kind for any purpose. While the term “document” implies a more narrow focus, for this resource this “document” encompasses any serialized object with a mime-type, it includes formal patient-centric documents (CDA), clinical notes, scanned paper, non-patient specific documents like policy text, as well as a photo, video, or audio recording acquired or used in healthcare.  The DocumentReference resource provides metadata about the document so that the document can be discovered and managed.  The actual content may be inline base64 encoded data or provided by direct reference.")
[InventoryItem  0](inventoryitem.html "functional description of an inventory item used in inventory and supply-related workflows.")
[InventoryReport  0](inventoryreport.html "A report of inventory or stock items.")
[NutritionIntake  1](nutritionintake.html "A record of food or fluid that is being consumed by a patient.  A NutritionIntake may indicate that the patient may be consuming the food or fluid now or has consumed the food or fluid in the past.  The source of this information can be the patient, significant other (such as a family member or spouse), or a clinician.  A common scenario where this information is captured is during the history taking process during a patient visit or stay or through an app that tracks food or fluids consumed.   The consumption information may come from sources such as the patient's memory, from a nutrition label,  or from a clinician documenting observed intake.")
[NutritionOrder  2](nutritionorder.html "A request to supply a diet, formula feeding (enteral) or oral nutritional supplement to a patient/resident.")
[NutritionProduct  1](nutritionproduct.html "A food or supplement that is consumed by patients.")
[Observation N](observation.html "Measurements and simple assertions made about a patient, device or other subject.")
[ObservationDefinition  1](observationdefinition.html "Set of definitional characteristics for a kind of observation or measurement produced or consumed by an orderable health care service.")
[ServiceRequest  4](servicerequest.html "A record of a request for service such as diagnostic investigations, treatments, or operations to be performed.")
[Specimen  2](specimen.html "A sample to be used for analysis.")
[SpecimenDefinition  1](specimendefinition.html "A kind of specimen with associated set of requirements.")
[SupplyDelivery  1](supplydelivery.html "Record of delivery of what is supplied.")
[SupplyRequest  1](supplyrequest.html "A record of a non-patient specific request for a medication, substance, device, certain types of biologically derived product, and nutrition product used in the healthcare setting.")
[Task  3](task.html "A task to be performed.")
[Transport  1](transport.html "Record of transport.")
[VisionPrescription  3](visionprescription.html "An authorization for the provision of glasses and/or contact lenses to a patient.")
Patient Administration
[Account  2](account.html "A financial tool for tracking value accrued for a particular purpose.  In the healthcare field, used to track charges for a patient, cost centers, etc.")
[Appointment  3](appointment.html "A booking of a healthcare event among patient(s), practitioner(s), related person(s) and/or device(s) for a specific date/time. This may result in one or more Encounter(s).")
[AppointmentResponse  3](appointmentresponse.html "A reply to an appointment request for a patient and/or practitioner(s), such as a confirmation or rejection.")
[ChargeItem  1](chargeitem.html "The resource ChargeItem describes the provision of healthcare provider products for a certain patient, therefore referring not only to the product, but containing in addition details of the provision, like date, time, amounts and participating organizations and persons. Main Usage of the ChargeItem is to enable the billing process and internal cost allocation.")
[ChargeItemDefinition  1](chargeitemdefinition.html "The ChargeItemDefinition resource provides the properties that apply to the (billing) codes necessary to calculate costs and prices. The properties may differ largely depending on type and realm, therefore this resource gives only a rough structure and requires profiling for each type of billing code system.")
[Encounter  4](encounter.html "An interaction between healthcare provider(s), and/or patient(s) for the purpose of providing healthcare service(s) or assessing the health status of patient(s).")
[EncounterHistory  0](encounterhistory.html "A record of significant events/milestones key data throughout the history of an Encounter")
[Endpoint  2](endpoint.html "The technical details of an endpoint that can be used for electronic services, such as for web services providing XDS.b, a REST endpoint for another FHIR server, or a s/Mime email address. This may include any security context information.")
[EpisodeOfCare  2](episodeofcare.html "An association between a patient and an organization / healthcare provider(s) during which time encounters may occur. The managing organization assumes a level of responsibility for the patient during this time.")
[HealthcareService  4](healthcareservice.html "The details of a healthcare service available at a location or in a catalog.  In the case where there is a hierarchy of services (for example, Lab -> Pathology -> Wound Cultures), this can be represented using a set of linked HealthcareServices.")
[InsurancePlan  0](insuranceplan.html "Details of a Health Insurance product/plan provided by an organization.")
[Location  5](location.html "Details and position information for a place where services are provided and resources and participants may be stored, found, contained, or accommodated.")
[Organization  5](organization.html "A formally or informally recognized grouping of people or organizations formed for the purpose of achieving some form of collective action.  Includes companies, institutions, corporations, departments, community groups, healthcare practice groups, payer/insurer, etc.")
[OrganizationAffiliation  1](organizationaffiliation.html "Defines an affiliation/assotiation/relationship between 2 distinct organizations, that is not a part-of relationship/sub-division relationship.")
[Patient N](patient.html "Demographics and other administrative information about an individual or animal receiving care or other health-related services.")
[Person  4](person.html "Demographics and administrative information about a person independent of a specific health-related context.")
[Practitioner  5](practitioner.html "A person who is directly or indirectly involved in the provisioning of healthcare or related services.")
[PractitionerRole  4](practitionerrole.html "A specific set of Roles/Locations/specialties/services that a practitioner may perform, or has performed at an organization during a period of time.")
[RelatedPerson  5](relatedperson.html "Information about a person that is involved in a patient's health or the care for a patient, but who is not the target of healthcare, nor has a formal responsibility in the care process.")
[Schedule  3](schedule.html "A container for slots of time that may be available for booking appointments.")
[Slot  3](slot.html "A slot of time on a schedule that may be available for booking appointments.")
[VerificationResult  1](verificationresult.html "Describes validation requirements, source(s), status and dates for one or more elements.")
Patient Care
[AdverseEvent  2](adverseevent.html "An event (i.e. any change to current patient status) that may be related to unintended effects on a patient or research participant. The unintended effects may require additional monitoring, treatment, hospitalization, or may result in death. The AdverseEvent resource also extends to potential or avoided events that could have had such effects. There are two major domains where the AdverseEvent resource is expected to be used. One is in clinical care reported adverse events and the other is in reporting adverse events in clinical  research trial management.  Adverse events can be reported by healthcare providers, patients, caregivers or by medical products manufacturers.  Given the differences between these two concepts, we recommend consulting the domain specific implementation guides when implementing the AdverseEvent Resource. The implementation guides include specific extensions, value sets and constraints.")
[AllergyIntolerance  3](allergyintolerance.html "Risk of harmful or undesirable, physiological response which is unique to an individual and associated with exposure to a substance.")
[CarePlan  2](careplan.html "Describes the intention of how one or more practitioners intend to deliver care for a particular patient, group or community for a period of time, possibly limited to care for a specific condition or set of conditions.")
[CareTeam  2](careteam.html "The Care Team includes all the people and organizations who plan to participate in the coordination and delivery of care.")
[ClinicalImpression  1](clinicalimpression.html "A record of a clinical assessment performed to determine what problem(s) may affect the patient and before planning the treatments or management strategies that are best to manage a patient's condition. Assessments are often 1:1 with a clinical consultation / encounter,  but this varies greatly depending on the clinical workflow. This resource is called "ClinicalImpression" rather than "ClinicalAssessment" to avoid confusion with the recording of assessment tools such as Apgar score.")
[Communication  2](communication.html "A clinical or business level record of information being transmitted or shared; e.g. an alert that was sent to a responsible provider, a public health agency communication to a provider/reporter in response to a case report for a reportable condition.")
[CommunicationRequest  2](communicationrequest.html "A request to convey information; e.g. the CDS system proposes that an alert be sent to a responsible provider, the CDS system proposes that the public health agency be notified about a reportable condition.")
[Condition  5](condition.html "A clinical condition, problem, diagnosis, or other event, situation, issue, or clinical concept that has risen to a level of concern.")
[ConditionDefinition  0](conditiondefinition.html "A definition of a condition and information relevant to managing it.")
[FamilyMemberHistory  2](familymemberhistory.html "Significant health conditions for a person related to the patient relevant in the context of care for the patient.")
[Flag  1](flag.html "Prospective warnings of potential issues when providing care to the patient.")
[Goal  2](goal.html "Describes the intended objective(s) for a patient, group or organization care, for example, weight loss, restoring an activity of daily living, obtaining herd immunity via immunization, meeting a process improvement objective, etc.")
[Linkage  0](linkage.html "Identifies two or more records (resource instances) that refer to the same real-world "occurrence".")
[Procedure  4](procedure.html "An action that is or was performed on or for a patient, practitioner, device, organization, or location. For example, this can be a physical intervention on a patient like an operation, or less invasive like long term services, counseling, or hypnotherapy.  This can be a quality or safety inspection for a location, organization, or device.  This can be an accreditation procedure on a practitioner for licensing.")
Public Health and Emergency Response
[Immunization  5](immunization.html "Describes the event of a patient being administered a vaccine or a record of an immunization as reported by a patient, a clinician or another party.")
[ImmunizationEvaluation  1](immunizationevaluation.html "Describes a comparison of an immunization event against published recommendations to determine if the administration is "valid" in relation to those  recommendations.")
[ImmunizationRecommendation  1](immunizationrecommendation.html "A patient's point-in-time set of recommendations (i.e. forecasting) according to a published schedule with optional supporting justification.")
Pharmacy
[FormularyItem  0](formularyitem.html "This resource describes a product or service that is available through a program and includes the conditions and constraints of availability.  All of the information in this resource is specific to the inclusion of the item in the formulary and is not inherent to the item itself.")
[Medication  4](medication.html "This resource is primarily used for the identification and definition of a medication, including ingredients, for the purposes of prescribing, dispensing, and administering a medication as well as for making statements about medication use.")
[MedicationAdministration  2](medicationadministration.html "Describes the event of a patient consuming or otherwise being administered a medication.  This may be as simple as swallowing a tablet or it may be a long running infusion. Related resources tie this event to the authorizing prescription, and the specific encounter between patient and health care practitioner. This event can also be used to record waste using a status of not-done and the appropriate statusReason.")
[MedicationDispense  2](medicationdispense.html "Indicates that a medication product is to be or has been dispensed for a named person/patient.  This includes a description of the medication product (supply) provided and the instructions for administering the medication.  The medication dispense is the result of a pharmacy system responding to a medication order.")
[MedicationKnowledge  1](medicationknowledge.html "Information about a medication that is used to support knowledge.")
[MedicationRequest  4](medicationrequest.html "An order or request for both supply of the medication and the instructions for administration of the medication to a patient. The resource is called "MedicationRequest" rather than "MedicationPrescription" or "MedicationOrder" to generalize the use across inpatient and outpatient settings, including care plans, etc., and to harmonize with workflow patterns.")
[MedicationStatement  4](medicationstatement.html "A record of a medication that is being consumed by a patient.   A MedicationStatement may indicate that the patient may be taking the medication now or has taken the medication in the past or will be taking the medication in the future.  The source of this information can be the patient, significant other (such as a family member or spouse), or a clinician.  A common scenario where this information is captured is during the history taking process during a patient visit or stay.   The medication information may come from sources such as the patient's memory, from a prescription bottle,  or from a list of medications the patient, clinician or other party maintains.
The primary difference between a medicationstatement and a medicationadministration is that the medication administration has complete administration information and is based on actual administration information from the person who administered the medication.  A medicationstatement is often, if not always, less specific.  There is no required date/time when the medication was administered, in fact we only know that a source has reported the patient is taking this medication, where details such as time, quantity, or rate or even medication product may be incomplete or missing or less precise.  As stated earlier, the Medication Statement information may come from the patient's memory, from a prescription bottle or from a list of medications the patient, clinician or other party maintains.  Medication administration is more formal and is not missing detailed information.")
Structured Documents
[Composition  4](composition.html "A set of healthcare-related information that is assembled together into a single logical package that provides a single coherent statement of meaning, establishes its own context and that has clinical attestation with regard to who is making the statement. A Composition defines the structure and narrative content necessary for a document. However, a Composition alone does not constitute a document. Rather, the Composition must be the first entry in a Bundle where Bundle.type=document, and any other resources referenced from Composition must be included as subsequent entries in the Bundle (for example Patient, Practitioner, Encounter, etc.).")
Security
[AuditEvent  4](auditevent.html "A record of an event relevant for purposes such as operations, privacy, security, maintenance, and performance analysis.")
[Permission  0](permission.html "Permission resource holds access rules for a given data and context.")
[Provenance  4](provenance.html "Provenance of a resource is a record that describes entities and processes involved in producing and delivering or otherwise influencing that resource. Provenance provides a critical foundation for assessing authenticity, enabling trust, and allowing reproducibility. Provenance assertions are a form of contextual metadata and can themselves become important records with their own provenance. Provenance statement indicates clinical significance in terms of confidence in authenticity, reliability, and trustworthiness, integrity, and stage in lifecycle (e.g. Document Completion - has the artifact been legally authenticated), all of which may impact security, privacy, and trust policies.")
Terminology Infrastructure
[CodeSystem N](codesystem.html "The CodeSystem resource is used to declare the existence of and describe a code system or code system supplement and its key properties, and optionally define a part or all of its content.")
[ConceptMap  3](conceptmap.html "A statement of relationships from one set of concepts to one or more other concepts - either concepts in code systems, or data element/data element concepts, or classes in class models.")
[NamingSystem  4](namingsystem.html "A curated namespace that issues unique symbols within that namespace for the identification of concepts, people, devices, etc.  Represents a "System" used within the Identifier and Coding data types.")
[TerminologyCapabilities  1](terminologycapabilities.html "A TerminologyCapabilities resource documents a set of capabilities (behaviors) of a FHIR Terminology Server that may be used as a statement of actual server functionality or a statement of required or desired server implementation.")
[ValueSet N](valueset.html "A ValueSet resource instance specifies a set of codes drawn from one or more code systems, intended for use in a particular context. Value sets link between [[[CodeSystem]]] definitions and their use in coded elements.")
Additional Resources will be added in the future. A list of hypothesized resources can be found on the HL7 Confluence . Feel free to add any you think are missing or engage with one of the HL7 Work Groups  to submit a proposal  to define a resource of particular interest.
FHIR ®© HL7.org 2011+. FHIR R5 hl7.fhir.core#5.0.0 generated on Sun, Mar 26, 2023 15:26+1100.
Links: Search  | Version History | Contents | Glossary | QA | Compare to R4  | Compare to R4B  | | Propose a change
try { var currentTabIndex = sessionStorage.getItem('fhir-resourcelist-tab-index'); } catch(exception){ } if (!currentTabIndex) currentTabIndex = '0'; $( '#tabs' ).tabs({ active: currentTabIndex, activate: function( event, ui ) { var active = $('.selector').tabs('option', 'active'); currentTabIndex = ui.newTab.index(); document.activeElement.blur(); try { sessionStorage.setItem('fhir-resourcelist-tab-index', currentTabIndex); } catch(exception){ } } });