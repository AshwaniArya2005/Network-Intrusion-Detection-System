import { formatProbability } from "../utils/format";

function badgeClass(pred, isUnknown) {
  if (isUnknown) return "badge unknown";
  return pred === "Normal" ? "badge normal" : "badge attack";
}

// "accepted": the closest known class is the answer. "rejected": the model's most likely known class is below the open-set threshold, so the flow is shown as Unknown.
function decisionText(p) {
  if (p.open_set_decision === "rejected_below_threshold") {
    return `rejected: ${formatProbability(p.max_known_probability)} < ${formatProbability(p.open_set_threshold)}`;
  }
  if (p.open_set_decision === "accepted") return `accepted (threshold ${formatProbability(p.open_set_threshold)})`;
  return "open-set off";
}

export default function PredictionTable({ predictions, selectedId, onSelect }) {
  if (!predictions.length) {
    return <p className="empty-state">Upload a flow CSV to see predictions.</p>;
  }

  return (
    <table>
      <thead>
        <tr>
          <th>Flow ID</th>
          <th>Prediction</th>
          <th title="The model's most likely known class, shown even when the flow is rejected as Unknown">Closest known class</th>
          <th title="Probability of that class. Not a confidence that the flow is of that class when it is Unknown.">Its probability</th>
          <th title="Open-set rule: a flow is Unknown when the probability is below the threshold">Open-set decision</th>
          <th>Top Reason</th>
        </tr>
      </thead>
      <tbody>
        {predictions.map((p) => (
          <tr
            key={p.flow_id}
            className={`selectable ${selectedId === p.flow_id ? "selected" : ""}`}
            onClick={() => onSelect(p.flow_id)}
          >
            <td>{p.flow_id}</td>
            <td>
              <span className={badgeClass(p.prediction, p.is_unknown)}>{p.prediction}</span>
            </td>
            <td>{p.top_known_class ?? p.prediction}</td>
            <td>{formatProbability(p.max_known_probability ?? p.confidence)}</td>
            <td className={p.is_unknown ? "rejected" : ""}>{decisionText(p)}</td>
            <td>{p.shap_top_features[0]?.feature ?? "-"}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
