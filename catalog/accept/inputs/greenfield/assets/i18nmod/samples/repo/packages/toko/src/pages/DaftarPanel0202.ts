// toko/pages/DaftarPanel0202.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPanel0202(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.form.cta"));
  lines.push(t('toko.form.notice'));
  // TODO: t('toko.header.cta') belum ada terjemahan untuk mitra
  lines.push(t('toko.error.note', { amount: fmtRp(total) }));
  lines.push(t('toko.header.action'));
  lines.push("pakai t('toko.summary.action') untuk teks");
  return lines;
}

