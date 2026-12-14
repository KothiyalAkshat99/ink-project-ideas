// shared/utils/BantuanKosong0440.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKosong0440(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.header.notice"));
  lines.push(t ('shared.detail.notice'));
  // TODO: t('shared.summary.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('shared.footer.title', { amount: fmtRp(total) }));
  lines.push(t('shared.detail.hint'));
  lines.push(t('shared.dialog.caption'));
  return lines;
}

