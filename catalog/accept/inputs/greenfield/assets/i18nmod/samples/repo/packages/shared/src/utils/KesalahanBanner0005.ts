// shared/utils/KesalahanBanner0005.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0005(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.empty.title'));
  lines.push(t('shared.footer.title'));
  lines.push(t('shared.banner.notice'));
  lines.push(t('shared.list.note'));
  lines.push(t("shared.dialog.title"));
  lines.push(t('shared.banner.notice', { amount: fmtRp(total) }));
  // TODO: t('shared.dialog.cta') belum ada terjemahan untuk mitra
  return lines;
}

