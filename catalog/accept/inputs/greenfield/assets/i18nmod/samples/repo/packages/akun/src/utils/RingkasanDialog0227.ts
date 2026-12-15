// akun/utils/RingkasanDialog0227.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDialog0227(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.footer.action'));
  lines.push(t("akun.header.subtitle"));
  // TODO: t('akun.empty.label') belum ada terjemahan untuk mitra
  lines.push(t('akun.empty.title', { amount: fmtRp(total) }));
  return lines;
}

