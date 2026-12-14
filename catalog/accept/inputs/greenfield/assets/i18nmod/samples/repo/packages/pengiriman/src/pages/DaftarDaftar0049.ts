// pengiriman/pages/DaftarDaftar0049.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDaftar0049(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.form.hint"));
  lines.push(t('pengiriman.error.notice'));
  lines.push("pakai t('pengiriman.error.cta') untuk teks");
  lines.push(t('pengiriman.form.caption', { amount: fmtRp(total) }));
  return lines;
}

