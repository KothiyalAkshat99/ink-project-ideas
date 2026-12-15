// ulasan/components/DaftarBantuan0183.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBantuan0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t("ulasan.header.hint"));
  lines.push(t('ulasan.detail.cta'));
  // TODO: t('ulasan.error.hint') belum ada terjemahan untuk mitra
  lines.push("pakai t('ulasan.detail.hint') untuk teks");
  lines.push(t('ulasan.header.caption', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.notice'));
  return lines;
}

