import { useEffect, useRef, useState } from "react";
import {
  getDssActions,
  getDssAttribution,
  getDssBrief,
  getDssPortfolio,
  getDssPromise,
  getDssPromisePolicy,
  getDssRoutes,
  getDssScenario,
  getDssSellers,
  patchDssAction,
  postDssAction,
} from "../data/api.js";
import {
  detailOf,
  mapAttributionRow,
  mapDefaultCut,
  mapPortfolio,
  mapPromise,
  mapRouteRows,
  mapScenario,
  mapSellerRows,
  mapWeightPolicyRows,
  routeLabel,
  sellerIdentity,
} from "../data/dssAdapter.js";
import {
  pct,
  num,
  int,
  useData,
  YearSel,
  Errored,
  Skeleton,
  Empty,
  Pill,
} from "../utils/utils.js";
import {
  BLOCKS,
  BriefGroup,
  BriefList,
  CopyBtn,
  InlineError,
  KV,
  Note,
  Pop,
  PS,
  SG,
  SignedBar,
  Status,
  Takeaway,
  TIPS,
  Tip,
  Block,
} from "./dssParts.jsx";

const STAGE_NAMES = {
  approval: "Duyệt thanh toán",
  prep: "Người bán chuẩn bị",
  transit: "Vận chuyển",
};
const PAYMENT_NAMES = {
  credit_card: "Thẻ tín dụng",
  boleto: "Phiếu thanh toán (Boleto)",
  voucher: "Voucher",
  debit_card: "Thẻ ghi nợ",
};
const STATUS_LABELS = {
  "ước lượng ổn định (CI hẹp)": "Ước lượng ổn định",
  "chưa đủ bằng chứng": "Chưa đủ bằng chứng",
  "tác động âm": "Tác động âm",
};
const WEIGHT_NAMES = {
  Q1: "Hàng nhẹ",
  Q2: "Hàng vừa nhẹ",
  Q3: "Hàng vừa nặng",
  Q4: "Hàng nặng",
};
const weightLabel = (band) => WEIGHT_NAMES[band] || `Nhóm ${band}`;
const recordTargetLabel = (raw) => {
  const s = String(raw || "");
  if (s.includes("|")) {
    const [r, band] = s.split("|");
    return `${routeLabel(r)} · ${weightLabel(band)}`;
  }
  if (PAYMENT_NAMES[s]) return PAYMENT_NAMES[s];
  return routeLabel(s);
};
const fmtGmv = (v) => (v == null || !Number.isFinite(Number(v)) ? "" : `R$ ${int(Math.round(Number(v)))}`);
const pctSigned = (v) => (v == null ? "—" : (v > 0 ? "+" : "") + num(v * 100, 1) + "%");
const fmtTime = (s) => {
  try {
    return new Date(s).toLocaleString("vi-VN");
  } catch {
    return s || "";
  }
};

const ZERO_CUT = { approval: 0, prep: 0, transit: 0 };

export default function DssView({ year, setYear, sim, initRoute, onRouteContext }) {
  const [sort, setSort] = useState("rate");
  const [sel, setSel] = useState(initRoute ? String(initRoute).replace("→", "->") : null);
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [showAll, setShowAll] = useState(false);
  const [q, setQ] = useState(0.5);
  const [cutState, setCutState] = useState({ key: "", cut: ZERO_CUT });
  const [target, setTarget] = useState(0.05);
  const [policyScope, setPolicyScope] = useState("route");
  const [tab, setTab] = useState(null);
  const [selSeller, setSelSeller] = useState(null);
  const [flashKey, setFlashKey] = useState(null);
  const flashTimer = useRef(null);
  const [openSupport, setOpenSupport] = useState(false);
  const [toast, setToast] = useState(null);
  const [posting, setPosting] = useState(false);
  const [logFilter, setLogFilter] = useState("all");

  const brief = useData((signal) => getDssBrief(year, signal), [year], sim);
  const routesApi = useData((signal) => getDssRoutes(year, 1000, signal), [year], sim);
  const attrApi = useData((signal) => getDssAttribution(year, q, signal), [year, q], sim);
  const attr50Api = useData((signal) => getDssAttribution(year, 0.5, signal), [year], sim);
  const attr25Api = useData((signal) => getDssAttribution(year, 0.25, signal), [year], sim);
  const [attrCache, setAttrCache] = useState({ year: null, data: null });
  if (attrApi.data && (attrCache.data !== attrApi.data || attrCache.year !== year)) {
    setAttrCache({ year, data: attrApi.data });
  }
  const attrData = attrApi.data || (attrCache.year === year ? attrCache.data : null);
  const policyApi = useData((signal) => getDssPromisePolicy(year, signal), [year], sim);
  const sellersApi = useData((signal) => getDssSellers(year, signal), [year], sim);
  const portfolioApi = useData((signal) => getDssPortfolio(year, signal), [year], sim);
  const logApi = useData((signal) => getDssActions(signal), [], sim);

  const flagged = routesApi.data || [];
  const params = brief.data?.parameters;
  const routeRows = params ? mapRouteRows(attrData, flagged, params.min_orders) : [];
  const cur = routeRows.find((r) => r.route === sel) || routeRows[0] || null;
  const cutKey = `${year}|${cur?.route || ""}`;
  const cut = cutState.key === cutKey ? cutState.cut : ZERO_CUT;
  const setCut = (next) => setCutState({ key: cutKey, cut: next });

  const scenarioApi = useData(
    (signal) => (cur ? getDssScenario({ year, route: cur.route, cut }, signal) : null),
    [year, cur?.route, cut.approval, cut.prep, cut.transit],
    sim,
  );
  const promiseApi = useData(
    (signal) => (cur ? getDssPromise({ year, route: cur.route, target }, signal) : null),
    [year, cur?.route, target],
    sim,
  );

  const curRoute = cur?.route ?? null;
  const curLateRate = cur?.lateRate ?? null;
  const curLateOrders = cur?.lateOrders ?? null;
  const curOrderRoutes = cur?.orderRoutes ?? null;
  const curLevel = cur?.level ?? null;
  const curLowSample = !!cur?.lowSample;
  const curOwner = cur?.rootCause?.owner ?? null;

  useEffect(() => {
    if (!onRouteContext) return undefined;
    if (!curRoute) {
      onRouteContext(null);
      return undefined;
    }
    onRouteContext({
      route: curRoute,
      lateRate: curLateRate,
      lateOrders: curLateOrders,
      orderRoutes: curOrderRoutes,
      level: curLevel,
      lowSample: curLowSample,
      owner: curOwner,
    });
    return () => onRouteContext(null);
  }, [
    onRouteContext,
    curRoute,
    curLateRate,
    curLateOrders,
    curOrderRoutes,
    curLevel,
    curLowSample,
    curOwner,
  ]);

  const firstYear = useRef(true);
  useEffect(() => {
    if (firstYear.current) {
      firstYear.current = false;
      return;
    }
    setSel(null);
    setSelSeller(null);
    setFrom("");
    setTo("");
    setShowAll(false);
  }, [year]);

  const records = logApi.data || [];
  // Đối chiếu theo tuyến + mức + nội dung; GET trả bản ghi mới nhất trước nên
  // find() chọn đúng bản ghi vừa ghi nhận nếu có nhiều dòng trùng nội dung.
  const findRecord = (id, level, text) =>
    records.find(
      (l) =>
        l.action === "recommendation" &&
        l.route === String(id || "").slice(0, 20) &&
        String(l.level || "") === String(level || "").slice(0, 10) &&
        detailOf(l) === text &&
        l.status !== "cancelled",
    );
  const isDone = (id, level, text) => !!findRecord(id, level, text);

  const record = async ({ id, level, text }) => {
    setPosting(true);
    try {
      await postDssAction({
        action: "recommendation",
        route: String(id || "").slice(0, 20),
        level: String(level || "").slice(0, 10),
        detail: text,
      });
      logApi.retry();
      setToast("Đã ghi nhận khuyến nghị (chỉ ghi log, không thực thi).");
    } catch (e) {
      setToast("Không ghi nhận được: " + (e?.message || "lỗi kết nối"));
    } finally {
      setPosting(false);
    }
  };
  const patchStatus = async (row, status) => {
    if (!row?.id) return;
    setPosting(true);
    try {
      await patchDssAction(row.id, status);
      logApi.retry();
      setToast(
        status === "done"
          ? "Đã đánh dấu đã xử lý (theo dõi thủ công)."
          : "Đã hoàn tác; mục đã trở lại Tổng hợp hành động.",
      );
    } catch (e) {
      setToast("Không cập nhật được: " + (e?.message || "lỗi kết nối"));
    } finally {
      setPosting(false);
    }
  };
  const pendingCount = records.filter(
    (l) => l.action === "recommendation" && l.status === "recorded",
  ).length;
  const shownRecords = records.filter((l) =>
    logFilter === "all"
      ? l.status !== "cancelled"
      : logFilter === "done"
        ? l.status === "done"
        : l.status === "recorded",
  );
  const flash = (key) => {
    setFlashKey(key);
    if (flashTimer.current) clearTimeout(flashTimer.current);
    flashTimer.current = setTimeout(() => setFlashKey(null), 1800);
  };
  useEffect(() => () => { if (flashTimer.current) clearTimeout(flashTimer.current); }, []);
  const jump = (id) => {
    const el = document.getElementById("dss-" + id);
    if (el) {
      const reduced = window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;
      el.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
    }
  };
  const jumpRow = (attr, value, fallbackBlockId) => {
    const reduced = window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;
    const behavior = reduced ? "auto" : "smooth";
    const els = Array.from(document.querySelectorAll(`[${attr}]`));
    const targetEl = els.find((el) => el.getAttribute(attr) === value && el.offsetParent !== null);
    if (targetEl) {
      targetEl.scrollIntoView({ behavior, block: "center" });
    } else if (fallbackBlockId) {
      jump(fallbackBlockId);
    }
  };
  const go = (id) => {
    if (id === "promise" || id === "seller") {
      setOpenSupport(true);
      requestAnimationFrame(() => requestAnimationFrame(() => jump(id)));
    } else {
      jump(id);
    }
  };
  const onView = (v) => {
    if (v.type === "route") {
      if (v.route) {
        setFrom("");
        setTo("");
        setSel(v.route);
        setShowAll(true);
        flash("route:" + v.route);
        requestAnimationFrame(() =>
          requestAnimationFrame(() => jumpRow("data-route", v.route, "route")),
        );
      } else {
        jump("route");
      }
      return;
    }
    if (v.type === "promise") {
      if (v.route) setSel(v.route);
      setPolicyScope("route");
      setOpenSupport(true);
      if (v.route && v.weightBand) {
        const cellKey = `${v.route}|${v.weightBand}`;
        flash("weight:" + cellKey);
        requestAnimationFrame(() =>
          requestAnimationFrame(() =>
            jumpRow("data-weight-cell", cellKey, "promise"),
          ),
        );
      } else {
        requestAnimationFrame(() => requestAnimationFrame(() => jump("promise")));
      }
      return;
    }
    if (v.type === "seller") {
      setTab("ưu tiên");
      if (v.sellerId) {
        setSelSeller(v.sellerId);
        flash("seller:" + v.sellerId);
      }
      setOpenSupport(true);
      requestAnimationFrame(() =>
        requestAnimationFrame(() =>
          v.sellerId
            ? jumpRow("data-seller", v.sellerId, "seller")
            : jump("seller"),
        ),
      );
      return;
    }
    go(v.grp);
  };

  const frame = (body) => (
    <div className="space-y-4">
      <div className="panel px-4 py-2.5 flex flex-wrap items-center justify-end gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <YearSel year={year} setYear={setYear} />
          <Pop label="Cách đọc số liệu" w="w-[500px] max-h-[72vh] overflow-y-auto">
            <div className="text-xs text-slate-700 space-y-3.5 leading-relaxed">
              <div>
                <h3 className="text-sm font-semibold text-slate-900">1. Nhìn nhanh các nhãn cảnh báo</h3>
                <ul className="space-y-1.5 mt-1.5">
                  <li className="flex items-start gap-2">
                    <Status level="red" />
                    <span><b>Ưu tiên xử lý ngay:</b> tỷ lệ giao trễ cao gấp 2 lần mức trung bình toàn sàn trở lên.</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <Status level="yellow" />
                    <span><b>Cần theo dõi sát:</b> tỷ lệ giao trễ cao gấp 1,5 lần mức trung bình trở lên.</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <Pill t="Mẫu nhỏ" c="bg-slate-100 text-slate-700" />
                    <span><b>Còn ít đơn (&lt; 200 đơn):</b> tỷ lệ dễ nhảy lên xuống khi có thêm vài đơn mới, nên theo dõi thêm trước khi đầu tư lớn.</span>
                  </li>
                </ul>
                <p className="text-[11px] text-slate-500 mt-1.5">
                  Mẹo: rê chuột lên từng ô <b>Tỷ lệ trễ</b> để xem biên độ dao động ước tính — biên độ càng hẹp thì con số càng đáng tin cậy.
                </p>
              </div>
              <div className="border-t border-slate-100 pt-2.5">
                <h3 className="text-sm font-semibold text-slate-900">2. Hiểu nhanh các chỉ số trong 6 khối</h3>
                <ul className="list-disc pl-4 space-y-1.5 mt-1.5">
                  <li><b>Đơn-tuyến:</b> tính theo từng cặp <i>(đơn hàng × tuyến từ bang người bán đến bang khách)</i>. Giao sau ngày hẹn là <b>trễ</b>.</li>
                  <li><b>Giai đoạn nghẽn (Khối 2):</b> thanh kéo về <b>bên phải (+)</b> là khâu đang chậm hơn mặt bằng chung; kéo về <b>bên trái (−)</b> là khâu đó đang làm nhanh hơn chuẩn.</li>
                  <li><b>Mức rút ngắn (Khối 3):</b> ước tính số đơn kịp giao đúng hạn nếu rút ngắn thời gian xử lý — dùng để tham khảo trước khi lên kế hoạch.</li>
                  <li><b>Ngày cam kết (Khối 4):</b> kéo dài ngày hẹn giúp giảm tỷ lệ trễ hẹn nhưng <b>không làm hàng đi nhanh hơn</b>. Cột <b>Chênh ròng</b> màu <b className="text-teal-700">xanh (+)</b> là giảm trễ ròng, màu <b className="text-red-700">đỏ (−)</b> là hẹn quá gấp làm tăng đơn trễ.</li>
                  <li><b>Người bán “Cần thêm dữ liệu” (Khối 5):</b> người bán mới có dưới 30 đơn nên chưa đủ cơ sở để đánh giá tốt hay xấu.</li>
                </ul>
              </div>
              <div className="border-t border-slate-100 pt-2.5 bg-slate-50 -mx-3 -mb-3 px-3 py-2.5 rounded-b text-[11px] text-slate-600 space-y-1">
                <p><b>Lưu ý 1:</b> Không cộng dồn số đơn tránh được giữa các nhóm trong <i>Tổng hợp hành động</i>, vì cùng một đơn trễ có thể nằm ở cả nhóm Tuyến lẫn nhóm Người bán.</p>
                <p><b>Lưu ý 2:</b> Bấm <b>Ghi nhận khuyến nghị</b> chỉ lưu vào danh sách <i>Đã ghi nhận</i> ở góc dưới phải để theo dõi công việc, hệ thống không tự thay đổi vận hành thật.</p>
              </div>
            </div>
          </Pop>
        </div>
      </div>
      {body}
      <div className="fixed bottom-16 right-4 z-40">
        <Pop
          label={`Đã ghi nhận (${pendingCount})`}
          w="w-[420px] max-h-[70vh] overflow-y-auto bottom-full mb-2 !mt-0"
        >
          {logApi.error && <InlineError msg={logApi.error} retry={logApi.retry} />}
          <div className="flex flex-wrap gap-1 mb-2" role="group" aria-label="Lọc trạng thái ghi nhận">
            {[
              ["all", "Tất cả"],
              ["pending", "Chờ xử lý"],
              ["done", "Đã xử lý"],
            ].map(([k, t]) => (
              <button
                key={k}
                className={"btn !px-1.5 !py-0 text-[11px] " + (logFilter === k ? "btn-main" : "")}
                aria-pressed={logFilter === k}
                onClick={() => setLogFilter(k)}
              >
                {t}
              </button>
            ))}
          </div>
          {shownRecords.length ? (
            <ul className="text-xs">
              {shownRecords.map((l) => {
                const done = l.status === "done";
                const cancelled = l.status === "cancelled";
                return (
                  <li key={l.id} className="border-t border-slate-100 py-1.5 first:border-0">
                    <span className="text-slate-500">{fmtTime(l.created_at)}</span> · {l.action === "recommendation" ? "Khuyến nghị" : l.action}: <b>{recordTargetLabel(l.route)}</b>
                    {l.level && <> · <Status level={l.level} /></>}
                    <div className="text-slate-600">{detailOf(l)}</div>
                    <div className="mt-1 flex flex-wrap items-center gap-2">
                      {done ? (
                        <span className="text-[11px] text-teal-800">Đã xử lý · {fmtTime(l.updated_at)}</span>
                      ) : cancelled ? (
                        <span className="text-[11px] text-slate-500">Đã hủy · trả lại Tổng hợp hành động</span>
                      ) : (
                        <span className="text-[11px] text-amber-800">Chờ xử lý</span>
                      )}
                      {!cancelled && (
                        <>
                          <button className="btn !px-1.5 !py-0 text-[11px]" disabled={posting} onClick={() => patchStatus(l, "cancelled")}>
                            Hoàn tác
                          </button>
                          {!done && (
                            <button className="btn !px-1.5 !py-0 text-[11px]" disabled={posting} onClick={() => patchStatus(l, "done")}>
                              Đánh dấu đã xử lý (theo dõi thủ công)
                            </button>
                          )}
                        </>
                      )}
                    </div>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p className="text-xs text-slate-500">Chưa có ghi nhận nào.</p>
          )}
          <div className="mt-2 pt-2 border-t border-slate-100">
            <span className="text-[11px] text-slate-500">Chỉ ghi log, không thực thi hành động.</span>
          </div>
        </Pop>
      </div>
      <div className="fixed bottom-4 right-4 z-50 max-w-[90vw]" role="status" aria-live="polite">
        {toast && (
          <div className="bg-slate-900 text-white text-sm rounded px-4 py-2 shadow-lg flex items-center gap-3">
            {toast}
            <button className="text-slate-300" aria-label="Đóng" onClick={() => setToast(null)}>×</button>
          </div>
        )}
      </div>
    </div>
  );

  if (brief.error) return frame(<Errored msg={brief.error} retry={brief.retry} />);
  if (brief.loading || !brief.data) {
    return frame(<><Skeleton h={260} /><Skeleton h={260} /></>);
  }
  const cfg = brief.data.config;
  if (!cfg || !params) {
    return frame(<Errored msg="Thiếu config/parameters trong /brief" retry={brief.retry} />);
  }
  if (routesApi.error || (!attrData && attrApi.error)) {
    return frame(<Errored msg={routesApi.error || attrApi.error} retry={routesApi.error ? routesApi.retry : attrApi.retry} />);
  }
  if (routesApi.loading || !attrData) {
    return frame(<><Skeleton h={260} /><Skeleton h={260} /></>);
  }
  if (!routeRows.length) {
    return frame(<Empty msg="Chưa có tuyến nào đủ số đơn để phân tích" />);
  }

  const ends = (r) => String(r.route).split("->");
  const tally = (rows) => Object.entries(rows).sort((a, b) => a[0].localeCompare(b[0]));
  const fromOpts = tally(routeRows.reduce((m, r) => {
    const origin = ends(r)[0];
    m[origin] = (m[origin] || 0) + r.orderRoutes;
    return m;
  }, {}));
  const toOpts = tally(
    routeRows.filter((r) => !from || ends(r)[0] === from).reduce((m, r) => {
      const dest = ends(r)[1];
      m[dest] = (m[dest] || 0) + r.orderRoutes;
      return m;
    }, {}),
  );
  const toEff = toOpts.some(([d]) => d === to) ? to : "";
  const filtered = !!(from || toEff);
  const pool = routeRows.filter((r) => (!from || ends(r)[0] === from) && (!toEff || ends(r)[1] === toEff));
  const sorted = [...pool].sort((a, b) => (sort === "rate" ? b.lateRate - a.lateRate : b.lateOrders - a.lateOrders));
  const shownRows = showAll || filtered ? sorted : sorted.slice(0, 10);
  const nRed = flagged.filter((r) => r.level === "red").length;
  const nYel = flagged.filter((r) => r.level === "amber").length;
  const lowSample = (r) => r.orderRoutes < params.low_sample_threshold;

  const attrRow = cur ? mapAttributionRow(attrData, cur.route) : null;
  const shares = attrRow && attrRow.lateRate > 0
    ? [
        ["Duyệt thanh toán", attrRow.causeShares.approval, "#94a3b8"],
        ["Người bán chuẩn bị", attrRow.causeShares.prep, "#0f766e"],
        ["Vận chuyển", attrRow.causeShares.transit, "#b45309"],
        ["Chưa giải thích được (liên quan ngày cam kết)", attrRow.sharePromise, "#64748b"],
      ]
    : [];
  const shareMax = Math.max(0, ...shares.map(([, v]) => Math.abs(v || 0)));
  const topStage = attrRow?.topStage ? STAGE_NAMES[attrRow.topStage] || attrRow.topStage : null;
  const topShare = attrRow?.topStage ? attrRow.causeShares[attrRow.topStage] : null;

  const sc = scenarioApi.data ? mapScenario(scenarioApi.data) : null;
  const seriesMax = sc?.series?.length ? sc.series[sc.series.length - 1].cut : 5;
  const p25Raw = attr25Api.data && cur ? mapDefaultCut(attr25Api.data, cur.route) : null;
  const p50Raw = attr50Api.data && cur ? mapDefaultCut(attr50Api.data, cur.route) : null;
  const toIntCap = (v) => (v > 0 ? Math.max(1, Math.round(v)) : 0);
  const p25Cut = p25Raw
    ? {
        approval: toIntCap(p25Raw.appr),
        prep: toIntCap(p25Raw.prep),
        transit: toIntCap(p25Raw.transit),
      }
    : { approval: 0, prep: 0, transit: 0 };
  const stageMax = Object.fromEntries(
    ["approval", "prep", "transit"].map((k) => [
      k,
      p25Raw ? p25Cut[k] : Math.max(1, Math.round(seriesMax || 5)),
    ]),
  );
  const p50Cut = p50Raw
    ? {
        approval: Math.min(Math.round(p50Raw.appr), stageMax.approval),
        prep: Math.min(Math.round(p50Raw.prep), stageMax.prep),
        transit: Math.min(Math.round(p50Raw.transit), stageMax.transit),
      }
    : { approval: 0, prep: 0, transit: 0 };
  const hasP50 = p50Cut.approval > 0 || p50Cut.prep > 0 || p50Cut.transit > 0;
  const isAtP50 =
    hasP50 &&
    cut.approval === p50Cut.approval &&
    cut.prep === p50Cut.prep &&
    cut.transit === p50Cut.transit;
  const anyCut = cut.approval > 0 || cut.prep > 0 || cut.transit > 0;
  const scenText = sc && anyCut
    ? `Kịch bản cắt duyệt ${int(cut.approval)}, chuẩn bị ${int(cut.prep)}, vận chuyển ${int(cut.transit)} ngày → tránh ${int(sc.avoided)} đơn trễ`
    : "";
  const pp = promiseApi.data ? mapPromise(promiseApi.data) : null;
  const weightPolicyRows = mapWeightPolicyRows(policyApi.data);
  const weightOrder = { Q1: 1, Q2: 2, Q3: 3, Q4: 4 };
  const onRouteWeightRows = weightPolicyRows
    .filter((v) => v.route === cur?.route)
    .sort((a, b) => (weightOrder[a.weightBand] || 9) - (weightOrder[b.weightBand] || 9));
  const topWeightRows = [...weightPolicyRows]
    .sort((a, b) => (b.net - a.net) || (b.avoidable - a.avoidable) || (b.orders - a.orders))
    .slice(0, 5);
  const weightShown = policyScope === "top" ? topWeightRows : onRouteWeightRows;
  const sellerRows = mapSellerRows(sellersApi.data);
  const port = portfolioApi.data ? mapPortfolio(portfolioApi.data) : null;
  const segs = port?.segments || [];
  const segNames = segs.map((s) => s.segment);
  const activeTab = tab && segNames.includes(tab) ? tab : segNames[0] || null;
  const tabSellers = sellerRows
    .filter((s) => s.segment === activeTab)
    .sort((a, b) => b.lateOrders - a.lateOrders);
  const top10Sellers = tabSellers.slice(0, 10);
  const extraSeller =
    selSeller && !top10Sellers.some((s) => s.id === selSeller)
      ? tabSellers.find((s) => s.id === selSeller)
      : null;
  const shownSellers = extraSeller ? [extraSeller, ...top10Sellers] : top10Sellers;
  const routeSet = new Set(routeRows.map((r) => r.route));

  const br = brief.data;
  const ownerOf = (rows) =>
    Array.from(new Set((rows || []).map((r) => r.owner).filter(Boolean))).join(" · ") || "—";
  const flagOf = (route) => flagged.find((r) => r.route === route) || {};
  const briefRoute = (br.route_actions || []).map((a) => {
    const gmvText = a.gmv ? ` · doanh thu tuyến ~${fmtGmv(a.gmv)}` : "";
    const friendly = `Nếu rút ngắn cả 3 khâu về mức nhóm tốt, ước tính giảm khoảng ${int(a.avoided_orders)} đơn trễ (dao động ${int(a.avoided_ci_low)}–${int(a.avoided_ci_high)} đơn${gmvText}).`;
    return {
      key: "r|" + a.route,
      id: a.route,
      level: flagOf(a.route).level,
      main: routeLabel(a.route),
      pill: <Status level={flagOf(a.route).level} />,
      owner: a.owner,
      sub: friendly,
      text: friendly,
      view: { type: "route", route: a.route },
    };
  });
  const briefPay = (br.payment_actions || []).map((a) => {
    const label = PAYMENT_NAMES[a.payment_type] || a.payment_type;
    const gmvText = a.gmv ? ` · doanh thu nhóm ~${fmtGmv(a.gmv)}` : "";
    const friendly = `Nếu đẩy nhanh khâu duyệt thanh toán về mức tốt, ước tính giảm khoảng ${int(a.avoided_orders)} đơn trễ (dao động ${int(a.avoided_ci_low)}–${int(a.avoided_ci_high)} đơn${gmvText}).`;
    return {
      key: "p|" + a.payment_type,
      id: a.payment_type,
      level: "",
      main: label,
      pill: <Pill t={STATUS_LABELS[a.status] || a.status} c="bg-teal-50 text-teal-900" wrap />,
      owner: a.owner,
      sub: friendly,
      text: friendly,
      view: null,
    };
  });
  const briefProm = (br.promise_actions || []).map((a) => {
    const ps = PS[a.label] || PS.ok;
    const friendly = `Nếu đặt ngày hẹn giao ${int(a.needed_days)} ngày, giảm ròng khoảng ${int(a.net_avoided_orders)} đơn bị tính trễ (phát sinh ${int(a.new_late_orders)} đơn trễ mới). Lưu ý: chỉ đổi ngày hẹn, không làm hàng đi nhanh hơn.`;
    return {
      key: "c|" + a.route + "|" + a.weight_band,
      id: a.route + "|" + a.weight_band,
      level: "",
      main: `${routeLabel(a.route)} · ${weightLabel(a.weight_band)}`,
      pill: <Pill t={ps[0]} c={ps[1]} />,
      owner: a.owner,
      sub: friendly,
      text: friendly,
      view: { type: "promise", route: a.route, weightBand: a.weight_band, grp: "promise" },
    };
  });
  const briefSell = (br.seller_actions || []).map((a) => {
    const gmvText = a.gmv ? ` (doanh thu ~${fmtGmv(a.gmv)})` : "";
    const friendly = `Có ${int(a.late_orders)}/${int(a.orders)} đơn giao trễ (${pct(a.late_rate)}), cao hơn mặt bằng chung khoảng ${int(a.estimated_excess_late_orders)} đơn. Nên rà soát khâu chuẩn bị hàng với người bán này${gmvText}.`;
    return {
      key: "s|" + a.seller_id,
      id: a.seller_id,
      level: a.level,
      main: sellerIdentity(a),
      full: a.seller_id,
      copy: a.seller_id,
      pill: <Pill t={(SG[a.segment] || SG["cần thêm dữ liệu"])[0]} c={(SG[a.segment] || SG["cần thêm dữ liệu"])[1]} />,
      owner: a.owner,
      sub: friendly,
      text: friendly,
      view: { type: "seller", sellerId: a.seller_id, grp: "seller" },
    };
  });
  const briefMore = (br.low_sample_actions || []).map((a) => {
    const inBlock1 = routeSet.has(a.route);
    const tail = inBlock1 ? "" : ` (chưa đạt ngưỡng ${int(params.min_orders)} đơn nên chưa hiện ở Khối 1)`;
    const friendly = `Mới có ${int(a.orders)} đơn (${int(a.late_orders)} đơn trễ · ${pct(a.late_rate)}). Cần theo dõi thêm khoảng ${int(a.needed_orders)} đơn nữa để đủ dữ liệu đánh giá chắc chắn${tail}.`;
    return {
      key: "m|" + a.route,
      id: a.route,
      level: a.level,
      main: routeLabel(a.route),
      pill: <Pill t="Cần thêm dữ liệu" c="bg-slate-100 text-slate-700" />,
      owner: a.owner,
      sub: friendly,
      text: friendly,
      view: inBlock1 ? { type: "route", route: a.route } : null,
    };
  });
  const listProps = {
    done: (r) => isDone(r.id, r.level, r.text),
    onRec: (r) => record({ id: r.id, level: r.level, text: r.text }),
    onView,
    busy: posting,
  };

  return frame(
    <>
      <nav aria-label="Luồng quyết định" className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-2">
        {BLOCKS.map(([id, n, title]) => (
          <button key={id} onClick={() => go(id)} className="panel text-left p-2.5 hover:bg-slate-50">
            <div className="flex items-center gap-2">
              <span className="shrink-0 w-6 h-6 rounded-full bg-teal-700 text-white text-xs font-semibold grid place-items-center" aria-hidden="true">{n}</span>
              <span className="text-sm font-semibold leading-tight">{title}</span>
            </div>
          </button>
        ))}
      </nav>

      <Block
        id="route"
        aside={[
          ["rate", "Xếp theo tỷ lệ trễ"],
          ["count", "Xếp theo số đơn trễ"],
        ].map(([k, t]) => (
          <button key={k} className={"btn " + (sort === k ? "btn-main" : "")} aria-pressed={sort === k} onClick={() => setSort(k)}>{t}</button>
        ))}
      >
        <Takeaway>
          <b>{nRed} tuyến đỏ</b> và <b>{nYel} tuyến vàng</b> trong {routeRows.length} tuyến đủ mẫu (≥ {int(params.min_orders)} đơn-tuyến). Chọn một tuyến để xem các khối 2, 3 và 4.
        </Takeaway>
        <div className="flex flex-wrap items-center gap-2 mb-2">
          <div className="flex flex-wrap items-center gap-2" role="group" aria-label="Lọc tuyến theo điểm đi và điểm đến">
            <label className="text-xs text-slate-600 flex items-center gap-2">
              Điểm đi
              <select className="sel" value={from} onChange={(e) => { setFrom(e.target.value); setTo(""); }}>
                <option value="">Tất cả</option>
                {fromOpts.map(([o]) => <option key={o} value={o}>{o}</option>)}
              </select>
            </label>
            <span aria-hidden="true" className="text-slate-400">→</span>
            <label className="text-xs text-slate-600 flex items-center gap-2">
              Điểm đến
              <select className="sel" value={toEff} onChange={(e) => setTo(e.target.value)}>
                <option value="">Tất cả</option>
                {toOpts.map(([d]) => <option key={d} value={d}>{d}</option>)}
              </select>
            </label>
            {filtered && <button className="btn" onClick={() => { setFrom(""); setTo(""); }}>Xoá lọc</button>}
          </div>
          <span className="text-xs text-slate-500" aria-live="polite">Hiển thị {shownRows.length}/{pool.length} tuyến</span>
          {!filtered && pool.length > 10 && (
            <button className="btn" aria-expanded={showAll} onClick={() => setShowAll(!showAll)}>
              {showAll ? "Thu gọn (top 10)" : `Xem tất cả (${pool.length})`}
            </button>
          )}
        </div>
        {!pool.length ? (
          <p className="text-sm text-slate-600 py-4 text-center">
            Không có tuyến nào khớp bộ lọc điểm đi / điểm đến.{" "}
            <button className="underline text-teal-800" onClick={() => { setFrom(""); setTo(""); }}>Xoá lọc</button>
          </p>
        ) : (
          <>
            <div className="hidden md:block overflow-auto max-h-[30rem]">
              <table className="w-full text-xs">
                <thead className="text-left text-slate-500 bg-white sticky top-0 z-10">
                  <tr>
                    <th className="py-1 px-2 sticky left-0 z-20 bg-white">Tuyến</th>
                    <th className="text-right px-2">Đơn-tuyến</th>
                    <th className="text-right px-2">Trễ</th>
                    <th className="text-right px-2"><Tip t={TIPS.ci}>Tỷ lệ trễ</Tip></th>
                    <th className="px-2">Trạng thái</th>
                  </tr>
                </thead>
                <tbody>
                  {shownRows.map((r) => {
                    const on = r.route === cur.route;
                    const ciText =
                      r.ciLow == null
                        ? null
                        : `Khoảng tin cậy 95% (Wilson): ${pct(r.ciLow)} – ${pct(r.ciHigh)}`;
                    const isFlash = flashKey === "route:" + r.route;
                    return (
                      <tr
                        key={r.route}
                        data-route={r.route}
                        onClick={() => setSel(r.route)}
                        className={
                          "border-t border-slate-100 cursor-pointer " +
                          (on ? "bg-teal-50" : "bg-white hover:bg-slate-50") +
                          (isFlash ? " ring-2 ring-inset ring-teal-500" : "")
                        }
                      >
                        <td className={"py-1.5 px-2 font-medium sticky left-0 bg-inherit border-l-4 " + (on ? "border-teal-600" : "border-transparent")}>
                          <button className="text-left" aria-pressed={on}>
                            {routeLabel(r.route)}{on && <span className="ml-2 text-[11px] font-normal text-teal-800">● đang xem</span>}
                          </button>
                        </td>
                        <td className="text-right px-2">{int(r.orderRoutes)}</td>
                        <td className="text-right px-2">{int(r.lateOrders)}</td>
                        <td className="text-right px-2 font-semibold">
                          {ciText ? <Tip t={ciText}>{pct(r.lateRate)}</Tip> : pct(r.lateRate)}
                        </td>
                        <td className="px-2">
                          <Status level={r.level} />
                          {lowSample(r) && <> <Pill t="Mẫu nhỏ" c="bg-slate-100 text-slate-700" /></>}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <ul className="md:hidden space-y-2 max-h-[32rem] overflow-y-auto">
              {shownRows.map((r) => {
                const on = r.route === cur.route;
                const isFlash = flashKey === "route:" + r.route;
                return (
                  <li key={r.route} data-route={r.route}>
                    <button
                      aria-pressed={on}
                      onClick={() => setSel(r.route)}
                      className={
                        "w-full text-left panel p-3 " +
                        (on ? "border-teal-600 bg-teal-50" : "") +
                        (isFlash ? " ring-2 ring-teal-500" : "")
                      }
                    >
                      <div className="flex items-center justify-between gap-2">
                        <b>{routeLabel(r.route)}{on && <span className="ml-2 text-[11px] font-normal text-teal-800">● đang xem</span>}</b>
                        <span className="flex gap-1">
                          <Status level={r.level} />
                          {lowSample(r) && <Pill t="Mẫu nhỏ" c="bg-slate-100 text-slate-700" />}
                        </span>
                      </div>
                      <div className="text-xs text-slate-600 mt-1">
                        {int(r.orderRoutes)} đơn-tuyến · {int(r.lateOrders)} trễ ·{" "}
                        <b title={r.ciLow == null ? undefined : `Khoảng tin cậy 95%: ${pct(r.ciLow)} – ${pct(r.ciHigh)}`}>
                          {pct(r.lateRate)}
                        </b>
                      </div>
                    </button>
                  </li>
                );
              })}
            </ul>
          </>
        )}
        <Note>
          Tỷ lệ trễ chung <b>{pct(cfg.base_rate)}</b> (vs {cfg.base_rate_label}). Đỏ khi ≥ 2 lần, vàng khi ≥ 1,5 lần mức chung. Chỉ tuyến có ít nhất {int(params.min_orders)} đơn-tuyến mới xuất hiện trong danh sách chọn.
        </Note>
      </Block>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Block id="attr">
          {attrApi.error ? (
            <InlineError msg={attrApi.error} retry={attrApi.retry} />
          ) : attrRow && attrRow.lateRate > 0 ? (
            <>
              <Takeaway>
                Giai đoạn chiếm tỷ trọng lớn nhất trong đơn trễ của <b>{routeLabel(cur.route)}</b>: <b>{topStage || "—"}</b> ({pctSigned(topShare)}).
              </Takeaway>
              <div className="space-y-2">
                {shares.map(([t, v, color]) => (
                  <div key={t}>
                    <div className="flex justify-between text-xs"><span>{t}</span><b>{pctSigned(v)}</b></div>
                    <SignedBar v={v} max={shareMax} color={color} />
                  </div>
                ))}
              </div>
              <Note>
                Thanh kéo sang phải (+) là khâu chậm hơn mặt bằng chung; kéo sang trái (−) là khâu làm nhanh hơn chuẩn. Dựa trên {int(attrRow.orders)} đơn của tuyến này.
              </Note>
            </>
          ) : (
            <p className="text-sm text-slate-600">
              {attrRow ? "Tuyến này không có đơn trễ." : "Chưa có dữ liệu phân tích giai đoạn cho tuyến này."}
            </p>
          )}
          <details className="mt-3 text-xs">
            <summary className="cursor-pointer font-medium text-slate-700">Tùy chọn phân tích</summary>
            <div className="mt-2 flex flex-wrap items-center gap-2">
              <span className="text-slate-600">So với mức</span>
              {[
                [0.5, "Trung vị (mặc định)"],
                [0.25, "Tốt (P25)"],
              ].map(([v, t]) => (
                <button key={v} type="button" className={"btn " + (q === v ? "btn-main" : "")} aria-pressed={q === v} onClick={() => setQ(v)}>{t}</button>
              ))}
              {attrApi.loading && <span className="text-slate-500">Đang cập nhật…</span>}
            </div>
          </details>
        </Block>

        <Block
          id="cut"
          aside={
            <>
              <button
                type="button"
                className={"btn " + (isAtP50 ? "btn-main" : "")}
                disabled={!hasP50}
                title="Đặt 3 thanh trượt về mức khả thi đưa các khâu về ngang mặt bằng chung (P50)"
                onClick={() => setCut({ ...p50Cut })}
              >
                Đặt mức gợi ý (P50)
              </button>
              <button
                type="button"
                className="btn"
                disabled={!anyCut}
                onClick={() => setCut({ approval: 0, prep: 0, transit: 0 })}
              >
                Xoá
              </button>
            </>
          }
        >
          <div aria-live="polite" aria-atomic="true">
            {sc && anyCut ? (
              <Takeaway>
                Kịch bản này giúp <b>{routeLabel(cur.route)}</b> tránh được khoảng <b>{int(sc.avoided)}/{int(cur.lateOrders)}</b> đơn trễ (tỷ lệ trễ {pct(sc.baseline)} → {pct(sc.projected)}).
              </Takeaway>
            ) : (
              <Takeaway>
                Bấm <b>Đặt mức gợi ý (P50)</b> hoặc kéo thanh trượt để thử kịch bản cho <b>{routeLabel(cur.route)}</b>.
              </Takeaway>
            )}
          </div>
          {scenarioApi.error ? (
            <InlineError msg={scenarioApi.error} retry={scenarioApi.retry} />
          ) : !sc ? (
            <Skeleton h={110} />
          ) : (
            <>
              <div className="space-y-3">
                {[
                  ["approval", "Duyệt thanh toán"],
                  ["prep", "Người bán chuẩn bị"],
                  ["transit", "Vận chuyển"],
                ].map(([k, t]) => {
                  const maxDays = stageMax[k];
                  const meanDays = sc?.stageMeans?.[k];
                  const atTarget = p25Raw && maxDays === 0;
                  return (
                    <label key={k} className="flex items-center gap-3 text-xs">
                      <span className="w-36 shrink-0 leading-tight">
                        <span className="block">{t}</span>
                        {meanDays != null && (
                          <span className="block text-[11px] text-slate-500">
                            TB hiện tại {num(meanDays, 1)} ngày
                          </span>
                        )}
                      </span>
                      <input
                        type="range"
                        min="0"
                        max={atTarget ? 1 : maxDays}
                        step="1"
                        disabled={atTarget}
                        value={atTarget ? 0 : Math.min(cut[k], maxDays)}
                        onChange={(e) => setCut({ ...cut, [k]: +e.target.value })}
                        className={"flex-1 " + (atTarget ? "opacity-40 cursor-not-allowed" : "")}
                        aria-label={"Rút ngắn " + t}
                      />
                      <span className="w-24 shrink-0 text-right tabular-nums">
                        {atTarget ? (
                          <span className="text-[11px] font-medium text-teal-700">Đạt chuẩn P25</span>
                        ) : (
                          <>
                            <b>{cut[k] > 0 ? `−${int(cut[k])}` : "0"}</b>
                            <span className="text-slate-500"> / {int(maxDays)} ngày</span>
                          </>
                        )}
                      </span>
                    </label>
                  );
                })}
              </div>
              <div className="mt-4 grid grid-cols-3 gap-2">
                <div className="rounded bg-slate-50 border border-slate-100 px-3 py-2">
                  <div className="text-[11px] text-slate-500">Tỷ lệ trễ hiện tại</div>
                  <div className="text-base font-semibold text-slate-800 mt-0.5">{pct(sc.baseline)}</div>
                </div>
                <div className="rounded bg-slate-50 border border-slate-100 px-3 py-2">
                  <div className="text-[11px] text-slate-500">Tỷ lệ trễ dự báo</div>
                  <div className={"text-base font-semibold mt-0.5 " + (anyCut ? "text-teal-700" : "text-slate-800")}>{pct(sc.projected)}</div>
                </div>
                <div className="rounded bg-slate-50 border border-slate-100 px-3 py-2">
                  <div className="text-[11px] text-slate-500">Đơn trễ tránh được</div>
                  <div className={"text-base font-semibold mt-0.5 " + (anyCut ? "text-teal-700" : "text-slate-800")}>
                    {int(sc.avoided)}<span className="text-xs font-normal text-slate-500">/{int(cur.lateOrders)}</span>
                  </div>
                </div>
              </div>
              {anyCut && (
                <div className="mt-3">
                  <button className="btn btn-main" disabled={posting} onClick={() => record({ id: cur.route, level: cur.level, text: scenText })}>
                    Ghi nhận kịch bản
                  </button>
                </div>
              )}
              <Note>
                Mức gợi ý (P50) đưa các khâu về ngang mặt bằng chung; giới hạn tối đa là mức tham vọng theo top 25% nhanh nhất (P25, làm tròn số ngày nguyên). Mô phỏng theo giả định 1:1 và tự chặn theo thời gian thực của từng đơn.
              </Note>
            </>
          )}
        </Block>
      </div>

      <details id="dss-support" className="panel p-4 scroll-mt-16" open={openSupport} onToggle={(e) => setOpenSupport(e.currentTarget.open)}>
        <summary className="cursor-pointer font-semibold">Phân tích hỗ trợ: Ngày cam kết và Người bán</summary>
        <div className="mt-4 space-y-4">
          <Block id="promise">
            {promiseApi.error || policyApi.error ? (
              <InlineError msg={promiseApi.error || policyApi.error} retry={promiseApi.error ? promiseApi.retry : policyApi.retry} />
            ) : !pp ? (
              <Skeleton h={90} />
            ) : (
              <>
                <Takeaway>
                  Cần kéo dài cam kết của <b>{routeLabel(cur.route)}</b> thêm <b>{int(pp.extraDays)} ngày</b> để tỷ lệ trễ ≤ <b>{pct(target)}</b> (còn {pct(pp.lateAfter)}).
                </Takeaway>
                <div className="grid grid-cols-1 lg:grid-cols-[1fr_1.6fr] gap-5">
                  <div>
                    <div className="flex items-center justify-between gap-3 py-1.5 border-b border-slate-100 text-sm">
                      <span className="text-slate-600">Mục tiêu tỷ lệ trễ</span>
                      <select className="sel" value={target} onChange={(e) => setTarget(+e.target.value)}>
                        <option value={0.05}>5%</option>
                        <option value={0.1}>10%</option>
                      </select>
                    </div>
                    <KV k="Số ngày cần kéo dài">{int(pp.extraDays)} ngày</KV>
                    <KV k="Tỷ lệ trễ sau khi kéo dài">{pct(pp.lateAfter)}</KV>
                    <KV k="Tỷ lệ trễ hiện tại">{pct(cur.lateRate)}</KV>
                  </div>
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-2" role="group" aria-label="Phạm vi bảng ngày cam kết theo khối lượng hàng">
                      <button className={"btn " + (policyScope === "route" ? "btn-main" : "")} aria-pressed={policyScope === "route"} onClick={() => setPolicyScope("route")}>
                        Tuyến đang xem {onRouteWeightRows.length ? `(${onRouteWeightRows.length})` : ""}
                      </button>
                      <button className={"btn " + (policyScope === "top" ? "btn-main" : "")} aria-pressed={policyScope === "top"} onClick={() => setPolicyScope("top")}>
                        Top 5 cần điều chỉnh ({topWeightRows.length})
                      </button>
                    </div>
                    {!weightShown.length ? (
                      <div className="text-xs text-slate-600 bg-slate-50 rounded px-3 py-2" role="status">
                        <b>{routeLabel(cur.route)}</b> chưa có nhóm khối lượng nào đạt đủ {int(params.min_orders)} đơn để tách riêng.{" "}
                        <button className="underline text-teal-800" onClick={() => setPolicyScope("top")}>Xem Top 5 cần điều chỉnh</button>
                      </div>
                    ) : (
                      <div className="overflow-x-auto">
                        <table className="w-full text-xs">
                          <thead className="text-left text-slate-500">
                            <tr>
                              <th className="py-1 px-2">
                                {policyScope === "top" ? "Tuyến · Nhóm hàng" : `Nhóm hàng (${routeLabel(cur.route)})`}
                              </th>
                              <th className="text-right px-2"><Tip t={TIPS.currentPromise}>Cam kết hiện tại</Tip></th>
                              <th className="text-right px-2">Ngày cam kết cần</th>
                              <th className="px-2">Đánh giá</th>
                              <th className="text-right px-2">Đơn tránh được</th>
                              <th className="text-right px-2">Đơn trễ mới</th>
                              <th className="text-right px-2"><Tip t={TIPS.net}>Chênh ròng</Tip></th>
                            </tr>
                          </thead>
                          <tbody>
                            {weightShown.map((v) => {
                              const cellKey = `${v.route}|${v.weightBand}`;
                              const ps = PS[v.label] || PS.ok;
                              const isCur = v.route === cur?.route;
                              const isFlash = flashKey === "weight:" + cellKey;
                              const netColor =
                                v.net > 0
                                  ? "text-teal-700"
                                  : v.net < 0
                                    ? "text-red-700"
                                    : "text-slate-600";
                              return (
                                <tr
                                  key={cellKey}
                                  data-weight-cell={cellKey}
                                  onClick={policyScope === "top" ? () => setSel(v.route) : undefined}
                                  className={
                                    "border-t border-slate-100 " +
                                    (policyScope === "top" ? "cursor-pointer " : "") +
                                    (isFlash || (policyScope === "top" && isCur)
                                      ? "bg-teal-50 font-medium"
                                      : policyScope === "top"
                                        ? "hover:bg-slate-50"
                                        : "") +
                                    (isFlash ? " ring-2 ring-inset ring-teal-500" : "")
                                  }
                                >
                                  <td className="py-1.5 px-2 font-medium">
                                    {policyScope === "top"
                                      ? `${routeLabel(v.route)} · ${weightLabel(v.weightBand)}`
                                      : weightLabel(v.weightBand)}
                                    <span className="ml-1.5 text-[11px] font-normal text-slate-500">({int(v.orders)} đơn)</span>
                                  </td>
                                  <td className="text-right px-2 text-slate-600">{v.currentPromiseDays == null ? "—" : num(v.currentPromiseDays, 1)}</td>
                                  <td className="text-right px-2">{int(v.neededDays)}</td>
                                  <td className="px-2"><Pill t={ps[0]} c={ps[1]} /></td>
                                  <td className="text-right px-2">{int(v.avoidable)}</td>
                                  <td className="text-right px-2">{int(v.newLate)}</td>
                                  <td className={"text-right px-2 font-semibold " + netColor}>{v.net > 0 ? "+" : v.net < 0 ? "−" : ""}{int(Math.abs(v.net))}</td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>
                </div>
                {br.promise_summary && (
                  <p className="text-xs text-slate-600 mt-3">
                    Toàn hệ thống: trễ {int(br.promise_summary.late_orders_before)} → {int(br.promise_summary.late_orders_after)} đơn; ròng <b>{int(br.promise_summary.net_avoided_orders)}</b> (phát sinh {int(br.promise_summary.new_late_orders)} đơn trễ mới).
                  </p>
                )}
                <Note>Đổi ngày cam kết chỉ đổi định nghĩa “trễ”, không rút ngắn thời gian giao. Bảng tính theo từng nhóm khối lượng hàng ở mức phục vụ 95% (khớp trực tiếp với nhóm Chính sách cam kết trong Tổng hợp hành động).</Note>
              </>
            )}
          </Block>

          <Block id="seller">
            {portfolioApi.error || sellersApi.error ? (
              <InlineError msg={portfolioApi.error || sellersApi.error} retry={portfolioApi.error ? portfolioApi.retry : sellersApi.retry} />
            ) : !port ? (
              <Skeleton h={120} />
            ) : (
              <>
                <Takeaway>
                  {port.kCover50 <= 20 ? (
                    <>
                      Đơn trễ <b>tập trung khá cao</b>: 10 người bán đầu chiếm <b>{pct(port.topShare)}</b> đơn trễ (chỉ <b>{int(port.kCover50)} người</b> đã phủ một nửa) — ưu tiên làm việc trực tiếp với nhóm <b>Ưu tiên</b> bên dưới.
                    </>
                  ) : (
                    <>
                      Đơn trễ <b>phân tán rộng</b>: 10 người bán trễ nhiều nhất chỉ chiếm <b>{pct(port.topShare)}</b> tổng đơn trễ (cần tới <b>{int(port.kCover50)} người</b> mới phủ một nửa) — chỉ xử lý top người bán chưa đủ, nên kết hợp tối ưu theo tuyến.
                    </>
                  )}
                </Takeaway>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2" role="group" aria-label="Nhóm người bán">
                  {segs.map((s) => {
                    const sg = SG[s.segment] || SG["cần thêm dữ liệu"];
                    return (
                      <button key={s.segment} aria-pressed={activeTab === s.segment} onClick={() => setTab(s.segment)} className={"panel text-left p-3 hover:bg-slate-50 " + (activeTab === s.segment ? "border-teal-600 bg-teal-50" : "")}>
                        <Pill t={sg[0]} c={sg[1]} />
                        <div className="text-2xl font-semibold mt-1">{int(s.nSellers)} <span className="text-xs font-normal text-slate-600">người bán</span></div>
                        <div className="text-[11px] text-slate-500">{int(s.lateOrders)} đơn trễ ({pct(s.lateOrdersShare)})</div>
                      </button>
                    );
                  })}
                </div>
                <div className="overflow-x-auto mt-3">
                  <table className="w-full text-xs">
                    <thead className="text-left text-slate-500">
                      <tr>
                        <th className="py-1 px-2">Người bán</th>
                        <th className="text-right px-2">Đơn</th>
                        <th className="text-right px-2">Trễ</th>
                        <th className="text-right px-2">Tỷ lệ trễ</th>
                        <th className="text-right px-2"><Tip t={TIPS.review}>Tỷ lệ đánh giá xấu</Tip></th>
                      </tr>
                    </thead>
                    <tbody>
                      {shownSellers.map((s) => {
                        const on = s.id === selSeller;
                        const isFlash = flashKey === "seller:" + s.id;
                        return (
                          <tr
                            key={s.id}
                            data-seller={s.id}
                            onClick={() => setSelSeller(s.id)}
                            className={
                              "border-t border-slate-100 cursor-pointer " +
                              (on ? "bg-teal-50" : "hover:bg-slate-50") +
                              (isFlash ? " ring-2 ring-inset ring-teal-500" : "")
                            }
                          >
                            <td className={"py-1.5 px-2 font-medium border-l-4 " + (on ? "border-teal-600" : "border-transparent")}>
                              <span title={"Mã đầy đủ: " + s.id}>{sellerIdentity(s)}</span>
                              {on && <span className="ml-2 text-[11px] font-normal text-teal-800">● đang xem</span>}
                              <CopyBtn text={s.id} />
                            </td>
                            <td className="text-right px-2">{int(s.orders)}</td>
                            <td className="text-right px-2">{int(s.lateOrders)}</td>
                            <td className="text-right px-2 font-semibold">{pct(s.lateRate)}</td>
                            <td className="text-right px-2">{pct(s.badReviewRate)}</td>
                          </tr>
                        );
                      })}
                      {!shownSellers.length && <tr><td colSpan="5" className="py-4 text-center text-slate-500">Không có người bán nào trong nhóm này.</td></tr>}
                    </tbody>
                  </table>
                </div>
                <Note>
                  Hiển thị tối đa 10 người đầu mỗi nhóm. “Cần thêm dữ liệu” là các người bán có dưới {int(params.seller_min_orders)} đơn hàng nên chưa đủ cỡ mẫu để kết luận ổn định hay cần ưu tiên.
                </Note>
              </>
            )}
          </Block>
        </div>
      </details>

      <Block id="brief">
        <Takeaway>Bấm vào một dòng để xem chi tiết ở đúng khối tương ứng; bấm “Ghi nhận khuyến nghị” để lưu vào danh sách theo dõi (không tự thay đổi vận hành).</Takeaway>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-3 items-start">
          <BriefGroup src="route" onGo={go} title="Tuyến cần hành động" owner={ownerOf(br.route_actions)}><BriefList rows={briefRoute} {...listProps} /></BriefGroup>
          <BriefGroup src="attr" onGo={go} title="Thanh toán" owner={ownerOf(br.payment_actions)}><BriefList rows={briefPay} {...listProps} /></BriefGroup>
          <BriefGroup src="promise" onGo={go} title="Chính sách cam kết" owner={ownerOf(br.promise_actions)}><BriefList rows={briefProm} {...listProps} /></BriefGroup>
          <BriefGroup src="seller" onGo={go} title="Người bán" owner={ownerOf(br.seller_actions)}><BriefList rows={briefSell} {...listProps} /></BriefGroup>
          <BriefGroup src="route" onGo={go} title="Cần thêm dữ liệu" owner={ownerOf(br.low_sample_actions)}><BriefList rows={briefMore} {...listProps} /></BriefGroup>
        </div>
        <Note>
          Lưu ý: 5 nhóm trên có thể chứa cùng một số đơn trễ nên không cộng dồn giữa các nhóm. Hệ thống chỉ xét tuyến từ {int(params.min_orders)} đơn trở lên (dưới {int(params.low_sample_threshold)} đơn gắn “Mẫu nhỏ”) và người bán từ {int(params.seller_min_orders)} đơn trở lên.
        </Note>
      </Block>
    </>,
  );
}
