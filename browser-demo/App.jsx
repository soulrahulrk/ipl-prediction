import { useState, useEffect } from 'react';
import {
  Play,
  Pause,
  SkipBack,
  ChartNoAxesCombined,
  CalendarDays,
  Flag,
  Target,
} from 'lucide-react';
import data from './data.json';
import { Chart } from './Chart';
import CountUp from './CountUp';
export const brand = 'Innings',
  Logo = ChartNoAxesCombined;
const codes = {
  'Delhi Capitals': 'DC',
  'Punjab Kings': 'PBKS',
  'Royal Challengers Bengaluru': 'RCB',
  'Gujarat Titans': 'GT',
  'Mumbai Indians': 'MI',
  'Chennai Super Kings': 'CSK',
  'Rajasthan Royals': 'RR',
  'Sunrisers Hyderabad': 'SRH',
  'Lucknow Super Giants': 'LSG',
  'Kolkata Knight Riders': 'KKR',
};
export default function App() {
  const [game, change] = useState(2),
    [step, set] = useState(55),
    [playing, play] = useState(false);
  const [innings, view] = useState(0);
  const d = data[game][innings],
    [title, date] = d.name.split(' · '),
    [a, b] = title.split(' vs '),
    end = d.rows.length - 1;
  const [runs, wickets, score] = d.rows[step];
  useEffect(() => {
    if (!playing) return;
    const id = setTimeout(() => {
      if (step >= end) play(false);
      else set(step + 1);
    }, 240);
    return () => clearTimeout(id);
  }, [playing, step, end]);
  function seek(n) {
    play(false);
    set(n);
  }
  return (
    <>
      <div className="between hero-title">
        <h1>IPL replay</h1>
        <div className="flex">
          <CalendarDays size={18} />
          <select
            aria-label="Select match"
            className="field"
            id="match"
            value={game}
            onChange={(e) => {
              change(+e.target.value);
              seek(0);
            }}
          >
            {data.map((d, i) => (
              <option key={i} value={i}>
                {d[0].name}
              </option>
            ))}
          </select>
        </div>
      </div>
      <section className="board">
        <div className="rings" />
        <div className="eyebrow flex">
          <span className="indicator" />
          {date} &nbsp; / &nbsp; {innings === 0 ? 'First' : 'Second'} innings
        </div>
        <div className="teams">
          <div className="team" title={a}>
            {codes[a] ?? a.slice(0, 3).toUpperCase()}
          </div>
          <strong>{a}</strong>
          <i>vs</i>
          <div className="team" title={b}>
            {codes[b] ?? b.slice(0, 3).toUpperCase()}
          </div>
          <strong>{b}</strong>
        </div>
        <div className="numbers">
          <div>
            <small>Score / wickets</small>
            <strong>
              {runs}
              <span> / </span>
              {wickets}
            </strong>
          </div>
          <div>
            <small>Predicted total</small>
            <strong className="lime">{score.toFixed(1)}</strong>
          </div>
          <div>
            <small>Final total</small>
            <strong>
              <CountUp key={game + '-' + innings} to={Number(d.total)} duration={0.55} />
            </strong>
          </div>
          <div>
            <small>Absolute error</small>
            <strong>{Math.abs(score - d.total).toFixed(1)}</strong>
          </div>
        </div>
      </section>
      <section className="panel">
        <div className="between">
          <div className="tabs">
            {['1st innings', '2nd innings'].map((v, i) => (
              <button
                key={v}
                aria-pressed={i === innings}
                onClick={() => {
                  view(i);
                  seek(0);
                }}
              >
                {v}
              </button>
            ))}
          </div>
          <div className="flex key">
            <span className="flex">
              <Target size={16} />
              Estimate
            </span>
            <span className="flex">
              <Flag size={15} />
              Actual
            </span>
          </div>
        </div>
        <Chart
          key={game + '-' + innings}
          values={d.rows.map((r) => r[2])}
          target={+d.total}
          index={step}
          onSelect={seek}
          format={(v) => v.toFixed(0)}
        />
        <div className="flex player">
          <button
            className="btn"
            aria-label={playing ? 'Pause replay' : 'Play replay'}
            onClick={() => {
              if (step >= end) set(0);
              play(!playing);
            }}
          >
            {playing ? <Pause size={17} /> : <Play size={17} fill="currentColor" />}
          </button>
          <button aria-label="Restart innings" onClick={() => seek(0)}>
            <SkipBack size={17} />
          </button>
          <input
            id="step"
            aria-label="Innings snapshot"
            type="range"
            min="1"
            max={end + 1}
            value={step + 1}
            onChange={(e) => seek(+e.target.value - 1)}
          />
          <b>
            {step + 1} / {end + 1}
          </b>
        </div>
        <small>Saved XGBoost estimates for {a}. Each point is a recorded match snapshot.</small>
      </section>
    </>
  );
}
