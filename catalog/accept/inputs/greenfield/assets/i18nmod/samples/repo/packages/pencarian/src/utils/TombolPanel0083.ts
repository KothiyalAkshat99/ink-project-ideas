// pencarian/utils/TombolPanel0083.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPanel0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.form.subtitle') untuk teks");
  lines.push(t('pencarian.header.action'));
  lines.push(t("pencarian.footer.subtitle"));
  return lines;
}

