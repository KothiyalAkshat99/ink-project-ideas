// ulasan/components/PanelFormulir0417.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFormulir0417(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.form.notice", { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.title', { amount: fmtRp(total) }));
  lines.push(t("ulasan.summary.help"));
  return lines;
}

