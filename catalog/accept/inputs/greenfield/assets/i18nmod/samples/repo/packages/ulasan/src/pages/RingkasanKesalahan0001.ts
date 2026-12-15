// ulasan/pages/RingkasanKesalahan0001.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0001(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.notice'));
  lines.push(t('ulasan.error.notice', { amount: fmtRp(total) }));
  // TODO: t('ulasan.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.detail.hint'));
  lines.push(t("ulasan.footer.note"));
  lines.push(t('ulasan.summary.notice'));
  lines.push(t('ulasan.list.cta'));
  return lines;
}

