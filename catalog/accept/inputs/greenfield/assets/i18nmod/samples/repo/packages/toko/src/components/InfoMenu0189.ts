// toko/components/InfoMenu0189.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0189(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.dialog.label') untuk teks");
  lines.push(t('toko.summary.cta'));
  lines.push(t('toko.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('toko.list.title'));
  lines.push(t("toko.header.caption"));
  lines.push(t("toko.empty.title"));
  return lines;
}

