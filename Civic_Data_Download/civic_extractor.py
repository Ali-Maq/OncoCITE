"""
CIViC Evidence Items Complete Data Extraction - Python Implementation
This script extracts all evidence items with their related data into a denormalized pandas DataFrame.
"""

import time
from typing import Any, Dict, List, Optional

import pandas as pd
import requests


class CivicEvidenceExtractor:
    """Comprehensive extractor for CIViC evidence items with full denormalization."""

    def __init__(self):
        self.endpoint = "https://civicdb.org/api/graphql"
        self.headers = {"Content-Type": "application/json", "Accept": "application/json"}

    def get_comprehensive_query(self) -> str:
        """Return the comprehensive GraphQL query for evidence item denormalization."""
        return """
        query GetAllEvidenceData($first: Int!, $after: String) {
          evidenceItems(first: $first, after: $after, status: ALL) {
            totalCount
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              id
              name
              description
              evidenceLevel
              evidenceType
              evidenceDirection
              evidenceRating
              significance
              status
              therapyInteractionType
              variantOrigin

              molecularProfile {
                id
                name
                molecularProfileScore
                isComplex
                isMultiVariant
                rawName
                description
                molecularProfileAliases
                deprecated

                variants {
                  __typename
                  id
                  name
                  link
                  variantAliases
                  singleVariantMolecularProfileId

                  feature {
                    id
                    name
                    fullName
                    featureType
                    featureAliases
                    description
                    featureInstance {
                      __typename
                      ... on Gene {
                        id
                        name
                        entrezId
                      }
                      ... on Fusion {
                        id
                        name
                        fivePrimePartnerStatus
                        threePrimePartnerStatus
                        fivePrimeGene {
                          id
                          name
                          entrezId
                        }
                        threePrimeGene {
                          id
                          name
                          entrezId
                        }
                      }
                      ... on Factor {
                        id
                        name
                        ncitId
                      }
                    }
                  }

                  variantTypes {
                    id
                    name
                    soid
                    description
                    link
                  }

                  ... on GeneVariant {
                    hgvsDescriptions
                    clinvarIds
                    alleleRegistryId
                    openCravatUrl
                    maneSelectTranscript
                    coordinates {
                      chromosome
                      start
                      stop
                      coordinateType
                      referenceBuild
                      representativeTranscript
                      referenceBases
                      variantBases
                    }
                  }

                  ... on FusionVariant {
                    viccCompliantName
                    fivePrimeCoordinates {
                      chromosome
                      start
                      stop
                      coordinateType
                    }
                    threePrimeCoordinates {
                      chromosome
                      start
                      stop
                      coordinateType
                    }
                    fusion {
                      id
                      name
                      fivePrimePartnerStatus
                      threePrimePartnerStatus
                      fivePrimeGene {
                        id
                        name
                        entrezId
                      }
                      threePrimeGene {
                        id
                        name
                        entrezId
                      }
                    }
                  }

                  ... on FactorVariant {
                    ncitId
                    ncitDetails {
                      definitions {
                        definition
                        source
                      }
                      synonyms {
                        name
                        source
                      }
                    }
                  }
                }
              }

              disease {
                id
                name
                displayName
                doid
                diseaseAliases
                diseaseUrl
                deprecated
              }

              therapies {
                id
                name
                ncitId
                therapyAliases
                therapyUrl
                deprecated
              }

              phenotypes {
                id
                name
                hpoId
                description
                url
              }

              source {
                id
                citation
                citationId
                sourceType
                title
                authorString
                publicationYear
                publicationMonth
                publicationDay
                journal
                fullJournalTitle
                pmcId
                abstract
                ascoAbstractId
                openAccess
                retracted
                fullyCurated
                sourceUrl

                clinicalTrials {
                  id
                  nctId
                  url
                }
              }

              submissionEvent {
                id
                createdAt
                originatingUser {
                  id
                  username
                  displayName
                  role
                }
                organization {
                  id
                  name
                }
              }

              acceptanceEvent {
                id
                createdAt
                originatingUser {
                  id
                  username
                  displayName
                  role
                }
              }

              rejectionEvent {
                id
                createdAt
                originatingUser {
                  id
                  username
                  displayName
                  role
                }
              }

              assertions {
                id
                name
                summary
                description
                status
                assertionType
                assertionDirection
                significance
                ampLevel
                nccnGuidelineVersion
                regulatoryApproval
                fdaCompanionTest
              }

              flagged
              flags {
                totalCount
              }
              comments {
                totalCount
              }
              events {
                totalCount
              }
              openRevisionCount

              lastSubmittedRevisionEvent {
                id
                createdAt
              }
              lastAcceptedRevisionEvent {
                id
                createdAt
              }
              lastCommentEvent {
                id
                createdAt
              }

              link
            }
          }
        }
        """

    def query_graphql(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a GraphQL query against the CIViC API."""
        payload = {"query": query, "variables": variables or {}}
        response = requests.post(self.endpoint, headers=self.headers, json=payload, timeout=30)
        if response.status_code != 200:
            raise RuntimeError(f"Query failed with status {response.status_code}: {response.text}")
        return response.json()

    def safe_join(self, items: Optional[List[Any]], delimiter: str = "|") -> Optional[str]:
        """Safely join list items with delimiter, handling None values."""
        if not items:
            return None
        filtered = [str(item) for item in items if item is not None and str(item) != ""]
        if not filtered:
            return None
        return delimiter.join(filtered)

    def denormalize_evidence_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Denormalize a single evidence item into a flat dictionary."""
        flat: Dict[str, Any] = {}

        flat["evidence_id"] = item.get("id")
        flat["evidence_name"] = item.get("name")
        flat["evidence_description"] = item.get("description")
        flat["evidence_level"] = item.get("evidenceLevel")
        flat["evidence_type"] = item.get("evidenceType")
        flat["evidence_direction"] = item.get("evidenceDirection")
        flat["evidence_rating"] = item.get("evidenceRating")
        flat["evidence_significance"] = item.get("significance")
        flat["evidence_status"] = item.get("status")
        flat["therapy_interaction_type"] = item.get("therapyInteractionType")
        flat["variant_origin"] = item.get("variantOrigin")
        mp = item.get("molecularProfile") or {}
        if mp:
            flat["molecular_profile_id"] = mp.get("id")
            flat["molecular_profile_name"] = mp.get("name")
            flat["molecular_profile_score"] = mp.get("molecularProfileScore")
            flat["molecular_profile_is_complex"] = mp.get("isComplex")
            flat["molecular_profile_is_multi_variant"] = mp.get("isMultiVariant")
            flat["molecular_profile_raw_name"] = mp.get("rawName")
            flat["molecular_profile_description"] = mp.get("description")
            flat["molecular_profile_aliases"] = self.safe_join(mp.get("molecularProfileAliases"))

            variants = mp.get("variants") or []
            if variants:
                flat["variant_ids"] = self.safe_join([v.get("id") for v in variants])
                flat["variant_names"] = self.safe_join([v.get("name") for v in variants])
                flat["variant_aliases"] = self.safe_join([
                    self.safe_join(v.get("variantAliases"), ";") for v in variants
                ])
                flat["variant_links"] = self.safe_join([v.get("link") for v in variants])
                flat["variant_single_mp_ids"] = self.safe_join([
                    v.get("singleVariantMolecularProfileId") for v in variants
                ])

                flat["variant_hgvs_descriptions"] = self.safe_join(
                    [self.safe_join(v.get("hgvsDescriptions"), ";") for v in variants]
                )
                flat["variant_clinvar_ids"] = self.safe_join(
                    [self.safe_join(v.get("clinvarIds"), ";") for v in variants]
                )
                flat["variant_allele_registry_ids"] = self.safe_join(
                    [v.get("alleleRegistryId") for v in variants]
                )
                flat["variant_open_cravat_urls"] = self.safe_join([
                    v.get("openCravatUrl") for v in variants
                ])
                flat["variant_mane_select_transcripts"] = self.safe_join([
                    v.get("maneSelectTranscript") for v in variants
                ])

                flat["feature_ids"] = self.safe_join([v.get("feature", {}).get("id") for v in variants])
                flat["feature_names"] = self.safe_join([v.get("feature", {}).get("name") for v in variants])
                flat["feature_full_names"] = self.safe_join([
                    v.get("feature", {}).get("fullName") for v in variants
                ])
                flat["feature_types"] = self.safe_join([v.get("feature", {}).get("featureType") for v in variants])
                flat["feature_aliases"] = self.safe_join([
                    self.safe_join(v.get("feature", {}).get("featureAliases"), ";") for v in variants
                ])
                flat["feature_descriptions"] = self.safe_join([
                    v.get("feature", {}).get("description") for v in variants
                ])
                flat["feature_deprecated"] = self.safe_join([
                    str(v.get("feature", {}).get("deprecated")) for v in variants if v.get("feature") is not None
                ])

                gene_entrez_ids: List[Any] = []
                fusion_five_prime_genes: List[Any] = []
                fusion_three_prime_genes: List[Any] = []
                fusion_five_prime_statuses: List[Any] = []
                fusion_three_prime_statuses: List[Any] = []
                factor_ncit_ids: List[Any] = []
                for variant in variants:
                    feature = variant.get("feature") or {}
                    instance = feature.get("featureInstance") or {}
                    typename = instance.get("__typename")
                    if typename == "Gene":
                        entrez = instance.get("entrezId")
                        if entrez:
                            gene_entrez_ids.append(entrez)
                    elif typename == "Fusion":
                        five_gene = instance.get("fivePrimeGene") or {}
                        three_gene = instance.get("threePrimeGene") or {}
                        if five_gene.get("entrezId"):
                            gene_entrez_ids.append(five_gene.get("entrezId"))
                        if three_gene.get("entrezId"):
                            gene_entrez_ids.append(three_gene.get("entrezId"))
                        fusion_five_prime_genes.append(five_gene.get("name"))
                        fusion_three_prime_genes.append(three_gene.get("name"))
                        fusion_five_prime_statuses.append(instance.get("fivePrimePartnerStatus"))
                        fusion_three_prime_statuses.append(instance.get("threePrimePartnerStatus"))
                    elif typename == "Factor":
                        ncit = instance.get("ncitId")
                        if ncit:
                            gene_entrez_ids.append(ncit)
                        factor_ncit_ids.append(ncit)
                flat["gene_entrez_ids"] = self.safe_join(gene_entrez_ids)
                flat["fusion_five_prime_gene_names"] = self.safe_join(fusion_five_prime_genes)
                flat["fusion_three_prime_gene_names"] = self.safe_join(fusion_three_prime_genes)
                flat["fusion_five_prime_partner_statuses"] = self.safe_join(fusion_five_prime_statuses)
                flat["fusion_three_prime_partner_statuses"] = self.safe_join(fusion_three_prime_statuses)
                flat["factor_ncit_ids"] = self.safe_join(factor_ncit_ids)

                variant_type_names: List[Optional[str]] = []
                variant_type_soids: List[Optional[str]] = []
                variant_type_descriptions: List[Optional[str]] = []
                variant_type_links: List[Optional[str]] = []
                for variant in variants:
                    names = self.safe_join([t.get("name") for t in (variant.get("variantTypes") or [])], ";")
                    soids = self.safe_join([t.get("soid") for t in (variant.get("variantTypes") or [])], ";")
                    descriptions = self.safe_join([t.get("description") for t in (variant.get("variantTypes") or [])], ";")
                    links = self.safe_join([t.get("link") for t in (variant.get("variantTypes") or [])], ";")
                    variant_type_names.append(names)
                    variant_type_soids.append(soids)
                    variant_type_descriptions.append(descriptions)
                    variant_type_links.append(links)
                flat["variant_type_names"] = self.safe_join(variant_type_names)
                flat["variant_type_soids"] = self.safe_join(variant_type_soids)
                flat["variant_type_descriptions"] = self.safe_join(variant_type_descriptions)
                flat["variant_type_links"] = self.safe_join(variant_type_links)

                first_variant = variants[0]
                coords = first_variant.get("coordinates") or {}
                if first_variant.get("__typename") == "FusionVariant" and not coords:
                    coords = first_variant.get("fivePrimeCoordinates") or first_variant.get("threePrimeCoordinates") or {}
                if coords:
                    flat["chromosome"] = coords.get("chromosome")
                    flat["start_position"] = coords.get("start")
                    flat["stop_position"] = coords.get("stop")
                    flat["coordinate_type"] = coords.get("coordinateType")
                    flat["reference_build"] = coords.get("referenceBuild")
                    flat["representative_transcript"] = coords.get("representativeTranscript")
                    flat["reference_bases"] = coords.get("referenceBases")
                    flat["variant_bases"] = coords.get("variantBases")

        disease = item.get("disease") or {}
        if disease:
            flat["disease_id"] = disease.get("id")
            flat["disease_name"] = disease.get("name")
            flat["disease_display_name"] = disease.get("displayName")
            flat["disease_doid"] = disease.get("doid")
            flat["disease_aliases"] = self.safe_join(disease.get("diseaseAliases"))
            flat["disease_url"] = disease.get("diseaseUrl")
            flat["disease_deprecated"] = disease.get("deprecated")

        therapies = item.get("therapies") or []
        if therapies:
            flat["therapy_ids"] = self.safe_join([t.get("id") for t in therapies])
            flat["therapy_names"] = self.safe_join([t.get("name") for t in therapies])
            flat["therapy_ncit_ids"] = self.safe_join([t.get("ncitId") for t in therapies])
            flat["therapy_aliases"] = self.safe_join(
                [self.safe_join(t.get("therapyAliases"), ";") for t in therapies]
            )
            flat["therapy_urls"] = self.safe_join([t.get("therapyUrl") for t in therapies])
            flat["therapy_deprecated_flags"] = self.safe_join([str(t.get("deprecated")) for t in therapies])

        phenotypes = item.get("phenotypes") or []
        if phenotypes:
            flat["phenotype_ids"] = self.safe_join([p.get("id") for p in phenotypes])
            flat["phenotype_names"] = self.safe_join([p.get("name") for p in phenotypes])
            flat["phenotype_hpo_ids"] = self.safe_join([p.get("hpoId") for p in phenotypes])

        source = item.get("source") or {}
        if source:
            flat["source_id"] = source.get("id")
            flat["source_citation"] = source.get("citation")
            flat["source_citation_id"] = source.get("citationId")
            flat["source_type"] = source.get("sourceType")
            flat["source_title"] = source.get("title")
            flat["source_authors"] = source.get("authorString")
            flat["source_publication_year"] = source.get("publicationYear")
            flat["source_publication_month"] = source.get("publicationMonth")
            flat["source_publication_day"] = source.get("publicationDay")
            flat["source_journal"] = source.get("journal")
            flat["source_full_journal"] = source.get("fullJournalTitle")
            flat["source_pmcid"] = source.get("pmcId")
            flat["source_abstract"] = source.get("abstract")
            flat["source_asco_abstract_id"] = source.get("ascoAbstractId")
            flat["source_open_access"] = source.get("openAccess")
            flat["source_retracted"] = source.get("retracted")
            flat["source_fully_curated"] = source.get("fullyCurated")
            flat["source_url"] = source.get("sourceUrl")

            trials = source.get("clinicalTrials") or []
            if trials:
                flat["clinical_trial_nct_ids"] = self.safe_join([ct.get("nctId") for ct in trials])
                flat["clinical_trial_names"] = self.safe_join([ct.get("name") for ct in trials])

        submission = item.get("submissionEvent") or {}
        if submission:
            flat["submission_event_id"] = submission.get("id")
            flat["submission_date"] = submission.get("createdAt")
            user = submission.get("originatingUser") or {}
            flat["submitter_user_id"] = user.get("id")
            flat["submitter_username"] = user.get("username")
            flat["submitter_display_name"] = user.get("displayName")
            flat["submitter_role"] = user.get("role")
            org = submission.get("organization") or {}
            flat["submitter_organization_id"] = org.get("id")
            flat["submitter_organization_name"] = org.get("name")

        acceptance = item.get("acceptanceEvent") or {}
        if acceptance:
            flat["acceptance_event_id"] = acceptance.get("id")
            flat["acceptance_date"] = acceptance.get("createdAt")
            flat["acceptor_username"] = (acceptance.get("originatingUser") or {}).get("username")
            flat["acceptor_user_id"] = (acceptance.get("originatingUser") or {}).get("id")
            flat["acceptor_role"] = (acceptance.get("originatingUser") or {}).get("role")

        rejection = item.get("rejectionEvent") or {}
        if rejection:
            flat["rejection_event_id"] = rejection.get("id")
            flat["rejection_date"] = rejection.get("createdAt")
            flat["rejector_username"] = (rejection.get("originatingUser") or {}).get("username")
            flat["rejector_user_id"] = (rejection.get("originatingUser") or {}).get("id")
            flat["rejector_role"] = (rejection.get("originatingUser") or {}).get("role")

        assertions = item.get("assertions") or []
        if assertions:
            flat["assertion_ids"] = self.safe_join([a.get("id") for a in assertions])
            flat["assertion_names"] = self.safe_join([a.get("name") for a in assertions])
            flat["assertion_summaries"] = self.safe_join([a.get("summary") for a in assertions])
            flat["assertion_types"] = self.safe_join([a.get("assertionType") for a in assertions])
            flat["assertion_amp_levels"] = self.safe_join([a.get("ampLevel") for a in assertions])

        flat["is_flagged"] = item.get("flagged")
        flat["flag_count"] = (item.get("flags") or {}).get("totalCount", 0)
        flat["comment_count"] = (item.get("comments") or {}).get("totalCount", 0)
        flat["event_count"] = (item.get("events") or {}).get("totalCount", 0)
        flat["open_revision_count"] = item.get("openRevisionCount", 0)

        if item.get("lastSubmittedRevisionEvent"):
            flat["last_submitted_revision_date"] = item["lastSubmittedRevisionEvent"].get("createdAt")
        if item.get("lastAcceptedRevisionEvent"):
            flat["last_accepted_revision_date"] = item["lastAcceptedRevisionEvent"].get("createdAt")
        if item.get("lastCommentEvent"):
            flat["last_comment_date"] = item["lastCommentEvent"].get("createdAt")

        flat["civic_url"] = item.get("link")
        return flat

    def fetch_all_evidence_items(
        self,
        batch_size: int = 50,
        max_items: Optional[int] = None,
        verbose: bool = True,
    ) -> pd.DataFrame:
        """Fetch all evidence items with pagination and return as DataFrame."""
        all_items: List[Dict[str, Any]] = []
        has_next_page = True
        cursor: Optional[str] = None
        total_fetched = 0

        if verbose:
            print("Starting evidence item extraction...")
            print(f"Batch size: {batch_size}")
            print(f"Max items: {max_items if max_items else 'All'}")

        query = self.get_comprehensive_query()

        while has_next_page:
            variables = {"first": batch_size, "after": cursor}
            if verbose:
                print(f"\nFetching batch with cursor: {cursor}")
            try:
                result = self.query_graphql(query, variables)
            except Exception as exc:
                print(f"Error fetching page: {exc}")
                break

            if "errors" in result:
                print(f"GraphQL errors: {result['errors']}")
                break

            data = result.get("data", {}).get("evidenceItems") or {}
            items = data.get("nodes") or []

            for raw_item in items:
                denormalized = self.denormalize_evidence_item(raw_item)
                all_items.append(denormalized)
                total_fetched += 1
                if max_items and total_fetched >= max_items:
                    has_next_page = False
                    break

            if verbose:
                total = data.get("totalCount", "?")
                print(f"Fetched {len(items)} items. Total: {total_fetched}/{total}")

            page_info = data.get("pageInfo") or {}
            has_next_page = bool(page_info.get("hasNextPage")) and (not max_items or total_fetched < max_items)
            cursor = page_info.get("endCursor")

            time.sleep(0.1)

        if verbose:
            print(f"\nExtraction complete! Total items fetched: {len(all_items)}")

        df = pd.DataFrame(all_items)
        date_columns = [col for col in df.columns if "date" in col.lower() or "created_at" in col.lower()]
        for col in date_columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
        return df

    def save_to_csv(self, df: pd.DataFrame, filename: str = "civic_evidence_denormalized.csv") -> None:
        """Save DataFrame to CSV file."""
        df.to_csv(filename, index=False)
        print(f"Data saved to {filename}")

    def save_to_excel(self, df: pd.DataFrame, filename: str = "civic_evidence_denormalized.xlsx") -> None:
        """Save DataFrame to Excel file with formatting."""
        with pd.ExcelWriter(filename, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Evidence Items", index=False)
            worksheet = writer.sheets["Evidence Items"]
            for idx, col in enumerate(df.columns):
                max_length = max(df[col].astype(str).str.len().max(), len(col)) + 2
                worksheet.column_dimensions[self._excel_column_name(idx)].width = min(max_length, 50)
        print(f"Data saved to {filename}")

    def _excel_column_name(self, index: int) -> str:
        """Convert zero-based column index to Excel-style column name."""
        index += 1
        name = ""
        while index > 0:
            index, remainder = divmod(index - 1, 26)
            name = chr(65 + remainder) + name
        return name

    def _unique_from_split(self, series: Optional[pd.Series]) -> int:
        """Return unique count from pipe-delimited strings, handling empty series."""
        if series is None or series.empty:
            return 0
        cleaned = series.dropna()
        if cleaned.empty:
            return 0
        exploded = cleaned.astype(str).str.split("|").explode()
        exploded = exploded.dropna().astype(str).str.strip()
        exploded = exploded[exploded != ""]
        return exploded.nunique()

    def get_summary_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate summary statistics for the extracted data."""
        stats: Dict[str, Any] = {
            "total_evidence_items": len(df),
            "evidence_levels": df.get("evidence_level", pd.Series(dtype=object)).value_counts(dropna=False).to_dict(),
            "evidence_types": df.get("evidence_type", pd.Series(dtype=object)).value_counts(dropna=False).to_dict(),
            "evidence_status": df.get("evidence_status", pd.Series(dtype=object)).value_counts(dropna=False).to_dict(),
            "unique_genes": self._unique_from_split(df.get("feature_names")),
            "unique_diseases": df.get("disease_name", pd.Series(dtype=object)).dropna().nunique(),
            "unique_therapies": self._unique_from_split(df.get("therapy_names")),
            "sources_count": df.get("source_id", pd.Series(dtype=object)).dropna().nunique(),
            "accepted_items": int((df.get("evidence_status") == "ACCEPTED").sum()) if "evidence_status" in df else 0,
            "flagged_items": int(df.get("is_flagged", pd.Series(dtype=float)).fillna(False).astype(bool).sum()),
        }
        return stats


def main() -> pd.DataFrame:
    """Main function to extract CIViC evidence items."""
    extractor = CivicEvidenceExtractor()
    print("=" * 60)
    print("CIViC Evidence Item Extraction")
    print("=" * 60)

    df = extractor.fetch_all_evidence_items(batch_size=50, max_items=None, verbose=True)

    print("\n" + "=" * 60)
    print("Extraction Summary")
    print("=" * 60)
    print(f"Total records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print("\nColumn names:")
    for idx, col in enumerate(df.columns, 1):
        print(f"  {idx:3d}. {col}")

    print("\n" + "=" * 60)
    print("Sample Data (first 5 rows)")
    print("=" * 60)
    print(df.head())

    stats = extractor.get_summary_statistics(df)
    print("\n" + "=" * 60)
    print("Data Statistics")
    print("=" * 60)
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"{key}:")
            for sub_key, sub_value in value.items():
                print(f"  {sub_key}: {sub_value}")
        else:
            print(f"{key}: {value}")

    extractor.save_to_csv(df)
    # extractor.save_to_excel(df)  # Uncomment if Excel output is needed
    return df


if __name__ == "__main__":
    DATAFRAME = main()
