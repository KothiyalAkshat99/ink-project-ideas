// akun/utils/KartuRiwayat0350.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0350(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.footer.help"));
  lines.push(t('akun.footer.subtitle', { amount: fmtRp(total) }));
  // TODO: t('akun.empty.caption') belum ada terjemahan untuk mitra
  return lines;
}

