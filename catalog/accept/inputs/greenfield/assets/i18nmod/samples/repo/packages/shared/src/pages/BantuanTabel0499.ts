// shared/pages/BantuanTabel0499.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTabel0499(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.list.help') untuk teks");
  lines.push(tracker.t('klik'));
  // TODO: t('shared.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t('shared.footer.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.summary.label') untuk teks");
  return lines;
}

