// shared/components/InfoRiwayat0009.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRiwayat0009(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.cta', { amount: fmtRp(total) }));
  // TODO: t('shared.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('shared.banner.notice'));
  lines.push(t('shared.list.note'));
  lines.push(t('shared.detail.help'));
  return lines;
}

