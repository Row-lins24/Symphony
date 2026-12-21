import { useEffect, useMemo, useState, type FormEvent } from "react";
import {
  Activity, ArrowDownToLine, ArrowRight, ArrowUpRight, Bell, BookOpen,
  Bot, CalendarDays, Check, ChevronDown, CircleHelp, Clock3, FileText,
  FolderOpen, GraduationCap, LayoutDashboard, Library, Menu, MessageSquare,
  Search, Send, Settings2, ShieldCheck, Sparkles, Users, X,
} from "lucide-react";
import { authConfigured, signInWithInstitutionalGoogle, signOut, supabase } from "./auth";
import { trpc } from "./trpc";

type Page = "Overview" | "Course library" | "Study assistant" | "Discussions" | "Assignments";

const nav: { label: Page; icon: typeof LayoutDashboard }[] = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Course library", icon: Library },
  { label: "Study assistant", icon: Bot },
  { label: "Discussions", icon: MessageSquare },
  { label: "Assignments", icon: CalendarDays },
];

function Avatar({ initials = "G", tone = "lilac" }: { initials?: string; tone?: string }) {
  return <span className={`avatar ${tone}`}>{initials}</span>;
}

function AuthControl() {
  const [signedIn, setSignedIn] = useState(false);
  const [notice, setNotice] = useState("");
  const sessionCheck = trpc.getMySession.useQuery(undefined, { enabled: signedIn, retry: false });

  useEffect(() => {
    if (!supabase) return;
    void supabase.auth.getSession().then(({ data }) => setSignedIn(Boolean(data.session)));
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSignedIn(Boolean(session));
      setNotice("");
    });
    return () => subscription.unsubscribe();
  }, []);

  const handleAuth = async () => {
    setNotice("");
    try {
      if (signedIn) await signOut();
      else if (!authConfigured) setNotice("Supabase Auth is not configured. The app stays in demo mode.");
      else await signInWithInstitutionalGoogle();
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Sign-in could not be completed.");
    }
  };

  return <div className="auth-control">
    <button className="profile-button" onClick={handleAuth} aria-label={signedIn ? "Sign out" : "Sign in with DeKUT Google"}>
      <Avatar initials={signedIn ? "DK" : "G"} tone={signedIn ? "mint" : "lilac"} />
      <span><b>{signedIn ? "Institutional account" : "Guest"}</b><small>{signedIn ? sessionCheck.isSuccess ? "Account checked · demo data" : "Checking access…" : "Demo account"}</small></span>
      <ChevronDown size={14} />
    </button>
    {(notice || (signedIn && sessionCheck.isError)) && <div className="auth-notice" role="status">{notice || "Sign-in completed, but institutional API access is not configured or the account domain was not accepted."}<button onClick={() => setNotice("")} aria-label="Dismiss"><X size={12} /></button></div>}
  </div>;
}

function App() {
  const [page, setPage] = useState<Page>("Overview");
  const [selectedCourseId, setSelectedCourseId] = useState("cs-301");
  const [courseMenuOpen, setCourseMenuOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [search, setSearch] = useState("");
  const coursesQuery = trpc.listCourses.useQuery();
  const announcementsQuery = trpc.listAnnouncements.useQuery();
  const statusQuery = trpc.systemStatus.useQuery();
  const courses = coursesQuery.data ?? [];
  const selectedCourse = courses.find((course) => course.id === selectedCourseId) ?? courses[0];
  const resourcesQuery = trpc.listResources.useQuery(
    { courseId: selectedCourse?.id ?? "cs-301", search },
    { enabled: Boolean(selectedCourse) },
  );
  const resources = resourcesQuery.data ?? [];
  const announcements = announcementsQuery.data ?? [];

  const title = useMemo(() => page === "Overview" ? "Your learning space" : page, [page]);

  const navigate = (next: Page) => {
    setPage(next);
    setMobileMenuOpen(false);
  };

  return (
    <div className="app-shell">
      {mobileMenuOpen && <button className="mobile-scrim" onClick={() => setMobileMenuOpen(false)} aria-label="Close menu" />}
      <aside className={`sidebar ${mobileMenuOpen ? "open" : ""}`}>
        <div className="brand-row">
          <div className="brand-mark"><GraduationCap size={22} strokeWidth={2.2} /></div>
          <div className="brand-copy"><strong>campus<span>iq</span></strong><small>LEARN TOGETHER</small></div>
          <button className="icon-button sidebar-close" onClick={() => setMobileMenuOpen(false)} aria-label="Close navigation"><X size={18} /></button>
        </div>

        <button className="institution-select" aria-label="Institution">
          <span className="institution-emblem">D</span>
          <span className="institution-copy"><strong>DeKUT</strong><small>Computer Science</small></span>
          <ChevronDown size={15} />
        </button>

        <div className="sidebar-label">WORKSPACE</div>
        <nav className="primary-nav" aria-label="Main navigation">
          {nav.map(({ label, icon: Icon }) => (
            <button key={label} className={`nav-item ${page === label ? "active" : ""}`} onClick={() => navigate(label)}>
              <Icon size={18} strokeWidth={1.8} /><span>{label}</span>
              {label === "Discussions" && <span className="nav-count">3</span>}
            </button>
          ))}
        </nav>

        <div className="course-nav-head"><span className="sidebar-label">MY COURSES</span><button className="tiny-icon" title="Add course"><span>+</span></button></div>
        <div className="course-nav-list">
          {courses.map((course) => (
            <button key={course.id} className={`course-nav ${selectedCourse?.id === course.id ? "selected" : ""}`} onClick={() => { setSelectedCourseId(course.id); navigate("Course library"); }}>
              <span className={`course-dot ${course.color}`} />
              <span className="course-nav-text"><strong>{course.code}</strong><small>{course.name}</small></span>
              {course.unread > 0 && <span className="unread-dot" />}
            </button>
          ))}
          {courses.length === 0 && <p className="sidebar-empty">Loading courses…</p>}
        </div>

        <div className="sidebar-bottom">
          <div className="help-card"><div className="help-icon"><CircleHelp size={17} /></div><strong>Need a hand?</strong><p>Find your way around CampusIQ.</p><button onClick={() => navigate("Study assistant")}>Visit help centre <ArrowRight size={14} /></button></div>
          <button className="nav-item settings-link" onClick={() => navigate("Overview")}><Settings2 size={18} /><span>Settings</span></button>
          <div className="team-credit">A student project by <b>Odhiambo Jerry Rowlins</b> &amp; <b>Alvin Ndiritu Wanjiku</b></div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <button className="icon-button mobile-menu" onClick={() => setMobileMenuOpen(true)} aria-label="Open navigation"><Menu size={20} /></button>
          <div className="breadcrumbs"><span>Workspace</span><span className="crumb-slash">/</span><strong>{page}</strong></div>
          <div className="topbar-right">
            <div className="top-search"><Search size={16} /><input aria-label="Search CampusIQ" placeholder="Search courses, notes..." value={search} onChange={(e) => setSearch(e.target.value)} /><kbd>⌘ K</kbd></div>
            <div className="top-divider" />
            <button className="icon-button notification-button" aria-label="Notifications"><Bell size={18} /><i /></button>
            <div className="top-divider" />
            <AuthControl />
          </div>
        </header>

        <div className="content-wrap">
          <div className="demo-banner"><span className="demo-pulse" /><strong>DEMO MODE</strong><span>{statusQuery.data?.message ?? "Sample content only · service integrations are not connected."}</span><button onClick={() => navigate("Overview")} aria-label="Dismiss demo message"><X size={14} /></button></div>

          <div className="page-heading">
            <div><div className="eyebrow">MONDAY, DECEMBER 21, 2026 <span className="eyebrow-line" /></div><h1>{title}<span className="heading-period">.</span></h1><p className="heading-sub">A calmer place to find your course material and keep learning moving.</p></div>
            <div className="heading-actions"><button className="btn btn-quiet"><CalendarDays size={16} /> This week <ChevronDown size={14} /></button><button className="btn btn-primary" onClick={() => navigate("Course library")}><span>+</span> Open library</button></div>
          </div>

          {page === "Overview" && <Overview courses={courses} announcements={announcements} onNavigate={navigate} onSelectCourse={(id) => { setSelectedCourseId(id); navigate("Course library"); }} />}
          {page === "Course library" && <LibraryPage course={selectedCourse} courses={courses} resources={resources} search={search} setSearch={setSearch} courseMenuOpen={courseMenuOpen} setCourseMenuOpen={setCourseMenuOpen} setSelectedCourseId={setSelectedCourseId} loading={resourcesQuery.isLoading} />}
          {page === "Study assistant" && <AssistantPage course={selectedCourse} />}
          {(page === "Discussions" || page === "Assignments") && <ComingSoon page={page} onBack={() => navigate("Overview")} />}

          <footer className="page-footer"><span>CampusIQ <i>·</i> Built for DeKUT Computer Science</span><span><ShieldCheck size={13} /> Course-scoped by design</span></footer>
        </div>
      </main>
    </div>
  );
}

function Overview({ courses, announcements, onNavigate, onSelectCourse }: {
  courses: { id: string; code: string; name: string; term: string; color: string; progress: number; unread: number }[];
  announcements: { id: string; courseId: string; title: string; body: string; author: string; time: string; pinned: boolean }[];
  onNavigate: (page: Page) => void;
  onSelectCourse: (courseId: string) => void;
}) {
  return <>
    <section className="stats-grid">
      <article className="stat-card stat-courses"><div className="stat-top"><span className="stat-icon lavender"><BookOpen size={18} /></span><span className="stat-trend"><Activity size={14} /> Active</span></div><strong className="stat-number">03</strong><span className="stat-label">Enrolled courses</span><div className="mini-bars"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div></article>
      <article className="stat-card"><div className="stat-top"><span className="stat-icon pale-blue"><FolderOpen size={18} /></span><span className="stat-note">Across your courses</span></div><strong className="stat-number">24</strong><span className="stat-label">Resources available</span><div className="stat-bottom-link" onClick={() => onNavigate("Course library")}>Browse library <ArrowUpRight size={14} /></div></article>
      <article className="stat-card"><div className="stat-top"><span className="stat-icon pale-amber"><Clock3 size={18} /></span><span className="due-badge">1 due soon</span></div><strong className="stat-number">02</strong><span className="stat-label">Upcoming tasks</span><div className="task-progress"><span /><span /><span /></div></article>
      <article className="stat-card quote-stat"><div className="quote-mark">“</div><p>Small steps every day add up to big change.</p><span>— Your study reminder</span><div className="quote-sparkle"><Sparkles size={21} /></div></article>
    </section>

    <section className="section-block">
      <div className="section-heading"><div><div className="section-kicker">PICK UP WHERE YOU LEFT OFF</div><h2>Your courses</h2></div><button className="text-link" onClick={() => onNavigate("Course library")}>All courses <ArrowRight size={15} /></button></div>
      <div className="course-grid">
        {courses.map((course, index) => <button className="course-card" key={course.id} onClick={() => onSelectCourse(course.id)}>
          <div className={`course-card-art ${course.color}`}><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /><div className="course-code-pill">{course.code}</div><div className="art-index">0{index + 1}</div><div className="course-art-glyph">{index === 0 ? "∑" : index === 1 ? "{ }" : "✳"}</div></div>
          <div className="course-card-body"><div className="course-card-heading"><span className={`course-dot ${course.color}`} /><span>{course.term}</span><span className="card-menu">···</span></div><h3>{course.name}</h3><div className="course-progress-meta"><span>Course progress</span><b>{course.progress}%</b></div><div className="progress-track"><i style={{ width: `${course.progress}%` }} className={course.color} /></div><div className="course-card-footer"><span><FileText size={14} /> {course.id === "cs-301" ? "8" : "6"} resources</span><span><Users size={14} /> 32 students</span></div></div>
        </button>)}
      </div>
    </section>

    <section className="bottom-grid">
      <div className="panel announcements-panel"><div className="section-heading compact"><div><div className="section-kicker">THE LATEST</div><h2>Course updates</h2></div><button className="icon-button dots-button" aria-label="More announcements">···</button></div>
        <div className="announcement-list">{announcements.slice(0, 2).map((item, index) => <article className="announcement-item" key={item.id}><Avatar initials={index === 0 ? "JM" : "LW"} tone={index === 0 ? "lilac" : "mint"} /><div className="announcement-content"><div className="announcement-meta"><b>{item.author}</b><span>·</span><span>{item.time}</span>{item.pinned && <span className="pinned-label">PINNED</span>}</div><h3>{item.title}</h3><p>{item.body}</p></div><ArrowUpRight size={16} className="announcement-arrow" /></article>)}</div>
        <button className="panel-footer-link" onClick={() => onNavigate("Course library")}>View all course updates <ArrowRight size={14} /></button>
      </div>
      <div className="panel assistant-promo"><div className="assistant-orb"><div className="orb-core"><Sparkles size={22} /></div><i className="orb-dot dot-a" /><i className="orb-dot dot-b" /><i className="orb-dot dot-c" /></div><div className="section-kicker">YOUR COURSE COMPANION</div><h2>Make a little more sense<br />of your notes.</h2><p>Ask a question and get guidance grounded in course material—with sources you can check.</p><button className="btn btn-dark" onClick={() => onNavigate("Study assistant")}>Ask the study assistant <ArrowRight size={15} /></button><small><ShieldCheck size={13} /> Sources first. Answers you can verify.</small></div>
    </section>
  </>;
}

function LibraryPage({ course, courses, resources, search, setSearch, courseMenuOpen, setCourseMenuOpen, setSelectedCourseId, loading }: {
  course?: { id: string; code: string; name: string; term: string; color: string };
  courses: { id: string; code: string; name: string; term: string; color: string }[];
  resources: { id: string; courseId: string; title: string; type: string; topic: string; updated: string; trust: string; size: string }[];
  search: string;
  setSearch: (search: string) => void;
  courseMenuOpen: boolean;
  setCourseMenuOpen: (value: boolean) => void;
  setSelectedCourseId: (id: string) => void;
  loading: boolean;
}) {
  return <section className="library-view panel">
    <div className="library-toolbar"><div className="library-course-wrap"><button className="course-filter-button" onClick={() => setCourseMenuOpen(!courseMenuOpen)}><span className={`course-dot ${course?.color ?? "violet"}`} /><span><b>{course?.code ?? "Loading"}</b><small>{course?.name ?? "Course"}</small></span><ChevronDown size={16} /></button>{courseMenuOpen && <div className="course-dropdown">{courses.map((item) => <button key={item.id} onClick={() => { setSelectedCourseId(item.id); setCourseMenuOpen(false); }}><span className={`course-dot ${item.color}`} /><span><b>{item.code}</b><small>{item.name}</small></span>{item.id === course?.id && <Check size={15} />}</button>)}</div>}</div><div className="library-actions"><div className="inline-search"><Search size={16} /><input placeholder="Search this course" value={search} onChange={(e) => setSearch(e.target.value)} /></div><button className="btn btn-primary" title="Uploads will be enabled when Supabase Storage is configured"><span>+</span> Upload resource</button></div></div>
    <div className="library-tabs"><button className="active">All resources <span>{resources.length}</span></button><button>Verified</button><button>Recently added</button><button>My uploads</button><div className="library-sort">Sort: <b>Newest first</b><ChevronDown size={13} /></div></div>
    <div className="library-intro"><div><div className="section-kicker">COURSE LIBRARY</div><h2>{course?.name ?? "Course resources"}</h2><p>Materials shared for this course, organized by topic.</p></div><div className="library-intro-side"><span><ShieldCheck size={14} /> Verified by course staff</span><span><FileText size={14} /> {resources.length} items in this view</span></div></div>
    <div className="resource-table-head"><span>RESOURCE</span><span>TOPIC</span><span>STATUS</span><span>UPDATED</span><span /></div>
    {loading ? <div className="empty-state">Loading course resources…</div> : resources.length ? resources.map((resource) => <div className="resource-row" key={resource.id}><div className="resource-name"><span className={`file-type ${resource.type.toLowerCase()}`}>{resource.type === "PDF" ? <FileText size={18} /> : <FileText size={18} />}</span><span><b>{resource.title}</b><small>{resource.type} · {resource.size}</small></span></div><span className="topic-pill">{resource.topic}</span><span className={`trust-status ${resource.trust.toLowerCase()}`}>{resource.trust === "Verified" ? <ShieldCheck size={14} /> : <Clock3 size={14} />}{resource.trust}</span><span className="updated-cell">{resource.updated}</span><button className="icon-button resource-action" title="Downloads are disabled in demo mode"><ArrowDownToLine size={17} /></button></div>) : <div className="empty-state">No resources match that search. Try another keyword.</div>}
    <div className="library-note"><ShieldCheck size={15} /><span>Course materials are only visible to members of the course. Unverified content is clearly labelled.</span><button>About verification <ArrowRight size={13} /></button></div>
  </section>;
}

function AssistantPage({ course }: { course?: { id: string; code: string; name: string; color: string } }) {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<{ role: "user" | "assistant"; text: string }[]>([]);
  const ask = trpc.askAssistant.useMutation({
    onSuccess: (result, variables) => {
      setTurns((current) => [...current, { role: "user", text: variables.question }, { role: "assistant", text: result.answer }]);
      setQuestion("");
    },
    onError: () => {
      setTurns((current) => [...current, { role: "assistant", text: "Course retrieval is not ready. Your question was not stored or sent to a model." }]);
      setQuestion("");
    },
  });
  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!question.trim() || !course) return;
    ask.mutate({ courseId: course.id, question: question.trim() });
  };
  return <section className="assistant-layout">
    <div className="assistant-chat panel"><div className="chat-header"><div className="chat-title"><div className="ai-small-icon"><Sparkles size={17} /></div><div><b>Study assistant</b><small>Grounded in your course materials</small></div></div><div className="chat-course"><span className={`course-dot ${course?.color ?? "violet"}`} />{course?.code ?? "Select a course"}<ChevronDown size={13} /></div></div>
      <div className="chat-content">{turns.length === 0 ? <div className="chat-welcome"><div className="welcome-orbit"><Sparkles size={24} /></div><div className="section-kicker">A STUDY PARTNER, NOT A SHORTCUT</div><h2>What are you working<br />through today?</h2><p>Ask about a concept, a lecture note, or where to start. When connected, answers will include the course passages they use.</p><div className="suggestion-grid"><button onClick={() => setQuestion("Can you explain the difference between a primary key and a foreign key?")}>Explain a tricky concept <ArrowUpRight size={14} /></button><button onClick={() => setQuestion("Help me review the main ideas from this week's notes.")}>Help me revise this week <ArrowUpRight size={14} /></button></div><div className="demo-ai-note"><ShieldCheck size={14} /> Demo mode: no AI provider is connected, so no question is sent to an external model.</div></div> : <div className="chat-turns">{turns.map((turn, i) => <div className={`chat-turn ${turn.role}`} key={i}><span className="chat-avatar">{turn.role === "assistant" ? <Sparkles size={15} /> : "G"}</span><div><small>{turn.role === "assistant" ? "CampusIQ assistant · demo" : "You"}</small><p>{turn.text}</p></div></div>)}{ask.isPending && <div className="chat-turn assistant"><span className="chat-avatar"><Sparkles size={15} /></span><p>Preparing demo response…</p></div>}</div>}</div>
      <form className="chat-composer" onSubmit={submit}><textarea value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask a question about your course..." rows={2} /><div className="composer-bottom"><span><ShieldCheck size={13} /> Course-scoped · demo data only</span><div><button type="button" className="icon-button attach-button" title="File uploads not connected"><FileText size={16} /></button><button className="send-button" type="submit" disabled={!question.trim() || ask.isPending}><Send size={16} /></button></div></div></form>
    </div>
    <aside className="assistant-side"><div className="side-panel-heading"><div><div className="section-kicker">SESSION CONTEXT</div><h3>Your course</h3></div><button className="icon-button"><Settings2 size={16} /></button></div><div className="context-course"><div className={`context-course-mark ${course?.color ?? "violet"}`}><BookOpen size={20} /></div><div><b>{course?.code ?? "—"}</b><span>{course?.name ?? "No course selected"}</span></div></div><div className="context-divider" /><div className="side-panel-heading"><h3>How answers work</h3></div><ol className="how-list"><li><span>1</span><div><b>Search course material</b><small>Only content for your enrolled course.</small></div></li><li><span>2</span><div><b>Show the sources</b><small>See the page or slide behind an answer.</small></div></li><li><span>3</span><div><b>Say when it isn't sure</b><small>No useful source? It should abstain.</small></div></li></ol><div className="privacy-callout"><ShieldCheck size={16} /><span>Your questions should stay within the course context. Demo mode does not save or send them to an AI service.</span></div></aside>
  </section>;
}

function ComingSoon({ page, onBack }: { page: string; onBack: () => void }) {
  return <section className="coming-panel panel"><div className="coming-icon">{page === "Discussions" ? <MessageSquare size={24} /> : <CalendarDays size={24} />}</div><div className="section-kicker">COMING IN A LATER RELEASE</div><h2>{page} are on the roadmap.</h2><p>The first build is setting up course access and the resource library. {page} will be added in the collaboration and coursework releases.</p><button className="btn btn-primary" onClick={onBack}>Back to your workspace <ArrowRight size={15} /></button><small>Feature status: scaffolded, not connected.</small></section>;
}

export default App;
