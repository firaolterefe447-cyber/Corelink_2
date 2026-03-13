export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'EXPERT' | 'VISIONARY' | 'FOUNDER' | 'ADMIN';
  avatar: string | null;
  cover_image: string | null;
  is_verified: boolean;
  is_public: boolean;
  current_location: string | null;
  social_links?: SocialLink[];
  contact_methods?: ContactMethod[];
}

export interface SocialLink {
  id: number;
  platform: string;
  url: string;
  order: number;
}

export interface ContactMethod {
  id: number;
  method_type: string;
  value: string;
  is_primary: boolean;
}

export interface ExpertProfile {
  id: number;
  bio_narrative: string;
  cv_summary: string;
  years_experience: number;
  collaboration_status: string;
  admin_rating: number;
  headlines: ExpertHeadline[];
  skills: ExpertSkill[];
  credentials: ExpertCredential[];
  projects: ExpertProject[];
  experiences: ExpertExperience[];
  job_preferences: JobPreference[];
  thoughts: ExpertThought[];
}

export interface ExpertHeadline {
  id: number;
  title: string;
  is_primary: boolean;
}

export interface ExpertSkill {
  id: number;
  name: string;
  proficiency: number;
}

export interface ExpertCredential {
  id: number;
  title: string;
  issuer: string;
  year: number;
  url: string | null;
}

export interface ExpertProject {
  id: number;
  title: string;
  description: string;
  role: string;
  technologies: string;
  url: string | null;
  start_date: string;
  end_date: string | null;
  gallery: ProjectGalleryImage[];
}

export interface ProjectGalleryImage {
  id: number;
  image: string;
  caption: string;
}

export interface ExpertExperience {
  id: number;
  company_name: string;
  role_title: string;
  description: string;
  start_date: string;
  end_date: string | null;
  is_current: boolean;
  location: string;
}

export interface JobPreference {
  id: number;
  target_role_title: string;
  seeking: string;
  value_proposition: string;
  preferred_location: string;
  status: string;
  created_at: string;
}

export interface ExpertThought {
  id: number;
  content: string;
  created_at: string;
}

export interface VisionaryProfile {
  id: number;
  bio_narrative: string;
  headline: string;
  current_title: string;
  field_of_interest: string;
  location: string;
  right_now: string;
  collaboration_status: string;
  admin_rating: number;
  learning_targets: LearningTarget[];
  growth_logs: GrowthLog[];
  vision_blocks: VisionBlock[];
  certifications: Certification[];
  projects: VisionaryProject[];
}

export interface LearningTarget {
  id: number;
  skill_name: string;
  target_level: string;
  deadline: string | null;
  status: string;
}

export interface GrowthLog {
  id: number;
  title: string;
  description: string;
  date: string;
  impact_score: number;
}

export interface VisionBlock {
  id: number;
  title: string;
  content: string;
  order: number;
  icon: string;
}

export interface Certification {
  id: number;
  title: string;
  issuer: string;
  issue_date: string;
  expiry_date: string | null;
  credential_url: string | null;
}

export interface VisionaryProject {
  id: number;
  title: string;
  description: string;
  status: string;
  start_date: string;
  target_completion: string | null;
  gallery: ProjectGalleryImage[];
}

export interface FounderProfile {
  id: number;
  bio_narrative: string;
  vision_statement: string;
  admin_rating: number;
  companies: Company[];
}

export interface Company {
  id: number;
  name: string;
  slug: string;
  logo: string | null;
  sector: string;
  description: string;
  website: string | null;
  founded_year: number | null;
  team_size: string;
  email: string;
  location: string;
  verified: boolean;
  members?: CompanyMember[];
  services?: CompanyService[];
  milestones?: CompanyMilestone[];
  my_role?: string;
}

export interface CompanyMember {
  id: number;
  user: number;
  user_name: string;
  user_avatar: string | null;
  role: string;
  job_title: string;
  is_active: boolean;
}

export interface CompanyService {
  id: number;
  title: string;
  description: string;
  icon: string | null;
  order: number;
  gallery: ServiceGalleryImage[];
}

export interface ServiceGalleryImage {
  id: number;
  image: string;
  caption: string;
  order: number;
}

export interface CompanyMilestone {
  id: number;
  title: string;
  description: string;
  year: number;
  icon: string | null;
}

export interface Team {
  id: number;
  name: string;
  slug: string;
  mission: string;
  team_type: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED';
  leader: User;
  created_at: string;
  member_count: number;
  is_member: boolean;
  is_leader: boolean;
  members?: TeamMember[];
  has_pending_request?: boolean;
}

export interface TeamMember {
  id: number;
  user: User;
  role: string;
  joined_at: string;
}

export interface JoinRequest {
  id: number;
  applicant: User;
  team: number;
  team_name: string;
  message: string;
  status: string;
  created_at: string;
}

export interface JobPost {
  id: number;
  title: string;
  slug: string;
  description: string;
  requirements: string;
  benefits: string;
  job_type: string;
  location_type: string;
  location: string;
  salary_range: string | null;
  experience_level: string;
  status: string;
  deadline: string | null;
  posted_by: number;
  posted_by_name: string;
  posted_by_avatar: string | null;
  posted_by_verified?: boolean;
  applications_count: number;
  created_at: string;
  applications?: JobApplication[];
}

export interface JobApplication {
  id: number;
  job: number;
  job_title: string;
  applicant: number;
  applicant_name: string;
  applicant_avatar: string | null;
  cover_letter: string;
  resume_url: string | null;
  status: 'PENDING' | 'REVIEWING' | 'SHORTLISTED' | 'ACCEPTED' | 'REJECTED';
  created_at: string;
}

export interface NetworkPost {
  id: number;
  author: User;
  title: string;
  content: string;
  post_type: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface SearchResult {
  id: number;
  full_name: string;
  email: string;
  role: string;
  avatar: string;
  is_verified: boolean;
  current_location: string;
  headline?: string;
  field_of_interest?: string;
  bio_narrative?: string;
  skills?: string[];
  admin_rating?: number;
  absolute_score?: number;
}

export interface NexusFeedData {
  people: SearchResult[];
  posts: NetworkPost[];
  search_query: string;
  current_role: string;
  unread_msg_count: number;
}

export interface ExpertDashboardData {
  profile: ExpertProfile;
  user: User;
  managed_companies: Company[];
  has_company_access: boolean;
}

export interface VisionaryDashboardData {
  profile: VisionaryProfile;
  user: User;
  managed_companies: Company[];
  has_company_access: boolean;
}

export interface FounderDashboardData {
  profile: FounderProfile;
  user: User;
  companies: Company[];
  has_company_access: boolean;
}

export interface WorkspaceDashboardData {
  my_teams: Team[];
  my_requests: JoinRequest[];
  my_opportunities: JobPost[];
  my_applications: JobApplication[];
  unread_count: number;
}

export interface OpportunitiesFeedData {
  jobs: JobPost[];
  my_applications: JobApplication[];
  my_jobs: JobPost[];
  filters: {
    job_types: [string, string][];
    location_types: [string, string][];
    experience_levels: [string, string][];
  };
  current_role: string;
}

export interface ApplicantBoardData {
  job: JobPost;
  applications: JobApplication[];
  counts: {
    total: number;
    pending: number;
    accepted: number;
    rejected: number;
  };
}
