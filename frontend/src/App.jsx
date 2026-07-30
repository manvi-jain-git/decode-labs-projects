import { useState } from 'react';
import axios from 'axios';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

const API_URL = 'http://127.0.0.1:8000';

function App() {
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const onSubmit = async (e) => {
    e.preventDefault();
    if (!file || !jobDescription.trim()) {
      setError('Please upload a resume and paste a job description.');
      return;
    }

    setLoading(true);
    setError('');
    const formData = new FormData();
    formData.append('file', file);
    formData.append('job_description', jobDescription);

    try {
      const response = await axios.post(`${API_URL}/analyze`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed.');
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = async () => {
    if (!result) return;
    const response = await axios.post(`${API_URL}/download-report`, result, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'resume-analysis.pdf');
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  const chartData = [
    { name: 'Match', value: result?.match_percentage || 0 },
    { name: 'Gap', value: 100 - (result?.match_percentage || 0) }
  ];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <header className="mb-8 rounded-3xl border border-slate-800 bg-slate-900/80 p-8 shadow-2xl shadow-cyan-950/30">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-cyan-400">AI Resume Analyzer</p>
              <h1 className="mt-3 text-4xl font-semibold text-white sm:text-5xl">Turn your resume into a hiring-ready profile.</h1>
              <p className="mt-4 max-w-2xl text-lg text-slate-300">Upload a resume, paste a job description, and receive an ATS-focused match report with actionable recommendations.</p>
            </div>
            <div className="rounded-2xl border border-cyan-500/20 bg-cyan-500/10 px-4 py-3 text-sm text-cyan-200">
              <span className="font-semibold">Features:</span> PDF/DOCX parsing, NLP scoring, ATS insights, roadmap, PDF export
            </div>
          </div>
        </header>

        <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <form onSubmit={onSubmit} className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/40">
            <div className="mb-4">
              <label className="mb-2 block text-sm font-medium text-slate-300">Upload Resume</label>
              <label className="flex cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed border-slate-700 bg-slate-800/70 px-6 py-10 text-center transition hover:border-cyan-400 hover:bg-slate-800">
                <span className="text-lg font-semibold text-white">Drop your resume here</span>
                <span className="mt-2 text-sm text-slate-400">PDF or DOCX • Max size handled locally</span>
                <input type="file" accept=".pdf,.docx" className="hidden" onChange={(e) => setFile(e.target.files?.[0] || null)} />
              </label>
              {file && <p className="mt-2 text-sm text-cyan-300">Selected: {file.name}</p>}
            </div>

            <div className="mb-4">
              <label className="mb-2 block text-sm font-medium text-slate-300">Job Description</label>
              <textarea
                rows="10"
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the role description here..."
                className="w-full rounded-2xl border border-slate-700 bg-slate-800/70 px-4 py-3 text-sm text-slate-100 outline-none ring-0 focus:border-cyan-400"
              />
            </div>

            <button type="submit" disabled={loading} className="w-full rounded-2xl bg-cyan-500 px-4 py-3 font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-70">
              {loading ? 'Analyzing…' : 'Analyze Resume'}
            </button>
            {error && <p className="mt-3 text-sm text-rose-400">{error}</p>}
          </form>

          <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/40">
            <h2 className="text-xl font-semibold text-white">Live insights</h2>
            <p className="mt-2 text-sm text-slate-400">Once you submit a resume, the dashboard will summarize match quality and gap areas.</p>
            <div className="mt-6 flex items-center justify-center">
              <div className="h-56 w-56">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={chartData} dataKey="value" innerRadius={70} outerRadius={100} paddingAngle={3}>
                      <Cell fill="#06b6d4" />
                      <Cell fill="#334155" />
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="mt-4 text-center">
              <p className="text-4xl font-semibold text-cyan-400">{result?.match_percentage ?? 0}%</p>
              <p className="text-sm text-slate-400">Resume Match Percentage</p>
            </div>
          </div>
        </div>

        {result && (
          <div className="mt-8 space-y-6">
            <div className="grid gap-6 lg:grid-cols-3">
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <p className="text-sm text-slate-400">ATS Compatibility</p>
                <p className="mt-2 text-3xl font-semibold text-emerald-400">{result.ats_score}</p>
              </div>
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <p className="text-sm text-slate-400">Matching Skills</p>
                <p className="mt-2 text-3xl font-semibold text-cyan-400">{result.matching_skills.length}</p>
              </div>
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <p className="text-sm text-slate-400">Missing Skills</p>
                <p className="mt-2 text-3xl font-semibold text-amber-400">{result.missing_skills.length}</p>
              </div>
            </div>

            <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <h3 className="text-xl font-semibold">Resume Summary</h3>
                <p className="mt-3 text-sm leading-7 text-slate-300">{result.summary}</p>
              </div>
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <h3 className="text-xl font-semibold">Keyword Analysis</h3>
                <div className="mt-4 flex flex-wrap gap-2">
                  {result.keyword_analysis.map((kw) => (
                    <span key={kw} className="rounded-full border border-slate-700 bg-slate-800 px-3 py-1 text-sm text-slate-200">{kw}</span>
                  ))}
                </div>
              </div>
            </div>

            <div className="grid gap-6 xl:grid-cols-2">
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <h3 className="text-xl font-semibold">Matching Skills</h3>
                <div className="mt-4 flex flex-wrap gap-2">
                  {result.matching_skills.map((skill) => (
                    <span key={skill} className="rounded-full bg-emerald-500/15 px-3 py-2 text-sm text-emerald-300">{skill}</span>
                  ))}
                </div>
              </div>
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <h3 className="text-xl font-semibold">Missing Skills</h3>
                <div className="mt-4 flex flex-wrap gap-2">
                  {result.missing_skills.map((skill) => (
                    <span key={skill} className="rounded-full bg-amber-500/15 px-3 py-2 text-sm text-amber-300">{skill}</span>
                  ))}
                </div>
              </div>
            </div>

            <div className="grid gap-6 xl:grid-cols-2">
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <h3 className="text-xl font-semibold">Improvement Suggestions</h3>
                <ul className="mt-4 space-y-3 text-sm text-slate-300">
                  {result.suggestions.map((item) => (
                    <li key={item} className="rounded-2xl border border-slate-800 bg-slate-800/60 px-3 py-2">{item}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
                <h3 className="text-xl font-semibold">Recommended Job Roles</h3>
                <ul className="mt-4 space-y-3">
                  {result.recommended_roles.map((role) => (
                    <li key={role.role} className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-800/60 px-3 py-2 text-sm text-slate-200">
                      <span>{role.role}</span>
                      <span className="font-semibold text-cyan-400">{role.match}%</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6">
              <div className="flex items-center justify-between gap-4">
                <h3 className="text-xl font-semibold">Career Roadmap</h3>
                <button onClick={downloadReport} className="rounded-2xl border border-cyan-500/20 bg-cyan-500/10 px-4 py-2 text-sm font-semibold text-cyan-300">Download PDF</button>
              </div>
              <div className="mt-4 space-y-3">
                {result.roadmap.map((item) => (
                  <div key={item.skill} className="rounded-2xl border border-slate-800 bg-slate-800/60 p-4">
                    <div className="flex items-center justify-between">
                      <p className="font-semibold text-white">{item.skill}</p>
                      <span className="text-xs uppercase tracking-[0.2em] text-slate-400">{item.duration}</span>
                    </div>
                    <p className="mt-2 text-sm text-slate-300">{item.focus}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
