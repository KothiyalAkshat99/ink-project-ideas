// pencarian/pages/PilihanTombol0298.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0298(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.detail.caption') untuk teks");
  lines.push("pakai t('pencarian.form.caption') untuk teks");
  lines.push("pakai t('pencarian.header.action') untuk teks");
  lines.push(t("pencarian.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.list.cta', { amount: fmtRp(total) }));
  lines.push(t("pencarian.detail.title"));
  return lines;
}

