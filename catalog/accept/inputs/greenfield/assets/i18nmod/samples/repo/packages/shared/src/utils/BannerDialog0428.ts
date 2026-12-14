// shared/utils/BannerDialog0428.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDialog0428(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.detail.help'));
  lines.push(t('shared.error.label', { amount: fmtRp(total) }));
  lines.push(t('shared.list.action'));
  lines.push(t('shared.error.hint'));
  lines.push(t('shared.footer.title'));
  lines.push(t('shared.error.help'));
  return lines;
}

