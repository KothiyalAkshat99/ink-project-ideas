// pengiriman/pages/BantuanStatus0382.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanStatus0382(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.footer.notice') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.form.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.header.cta'));
  lines.push(t('pengiriman.footer.note'));
  return lines;
}

