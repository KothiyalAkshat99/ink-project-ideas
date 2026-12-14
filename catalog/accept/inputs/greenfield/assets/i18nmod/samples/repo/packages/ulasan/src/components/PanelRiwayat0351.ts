// ulasan/components/PanelRiwayat0351.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRiwayat0351(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.empty.help"));
  lines.push(t('ulasan.banner.label'));
  lines.push(t('ulasan.summary.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.hint'));
  // TODO: t('ulasan.summary.title') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.banner.help'));
  return lines;
}

