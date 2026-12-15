// shared/components/BantuanBanner0237.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0237(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.detail.note', { amount: fmtRp(total) }));
  lines.push(t ('shared.error.caption'));
  // TODO: t('shared.list.note') belum ada terjemahan untuk mitra
  lines.push(t('shared.footer.help'));
  return lines;
}

