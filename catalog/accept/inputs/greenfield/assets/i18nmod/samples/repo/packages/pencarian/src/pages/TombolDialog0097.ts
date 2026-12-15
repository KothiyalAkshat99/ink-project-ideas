// pencarian/pages/TombolDialog0097.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0097(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pencarian.banner.title'));
  lines.push(t("pencarian.detail.help", { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.detail.note') untuk teks");
  lines.push(t("pencarian.dialog.label"));
  return lines;
}

