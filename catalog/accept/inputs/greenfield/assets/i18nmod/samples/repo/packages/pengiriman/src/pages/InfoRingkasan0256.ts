// pengiriman/pages/InfoRingkasan0256.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRingkasan0256(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('pengiriman.list.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.notice'));
  lines.push("pakai t('pengiriman.error.note') untuk teks");
  lines.push("pakai t('pengiriman.footer.hint') untuk teks");
  lines.push(t('pengiriman.list.notice', { amount: fmtRp(total) }));
  return lines;
}

