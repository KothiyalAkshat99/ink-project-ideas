// pengiriman/pages/FormulirDetail0058.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDetail0058(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.dialog.title') untuk teks");
  lines.push(t('pengiriman.error.title', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.banner.note", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.action'));
  lines.push(t('pengiriman.list.title'));
  lines.push(t ('pengiriman.list.label'));
  lines.push(t ('pengiriman.summary.hint'));
  return lines;
}

