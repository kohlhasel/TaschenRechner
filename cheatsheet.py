from schach import Figur, gegner_farbe


class TestSpringer(Figur):
    def moegliche_zuege(self, brett: 'Schachbrett', beachte_bedrohung=True):
        ret=[]

        moegliche_zuege = []
        moegliche_zuege.append(self.position.plus(1,2))
        moegliche_zuege.append(self.position.plus(1,-2))

        moegliche_zuege.append(self.position.plus(-1,2))
        moegliche_zuege.append(self.position.plus(-1,-2))

        moegliche_zuege.append(self.position.plus(2,1))
        moegliche_zuege.append(self.position.plus(2,-1))
        moegliche_zuege.append(self.position.plus(-2,-1))
        moegliche_zuege.append(self.position.plus(-2,1))

        for moeglicher_zug in moegliche_zuege:
            if moeglicher_zug in brett.brett:
                ret.append(moeglicher_zug)

        bewegt = [x for x in ret if brett.brett[x].farbe == 'neutral']
        schlaegt = [x for x in ret if brett.brett[x].farbe == gegner_farbe(self)]
        if beachte_bedrohung:
            ret_schlaegt = []
            ret_bewegt = []
            for zug in schlaegt:
                self.probier_zug_aus_ob_er_legal_waere(brett, ret_schlaegt, zug)
            for zug in bewegt:
                self.probier_zug_aus_ob_er_legal_waere(brett, ret_bewegt, zug)

            return Zuege(bewegt=ret_bewegt, schlaegt=ret_schlaegt)
        return Zuege(bewegt=ret, schlaegt=schlaegt)

    def probier_zug_aus_ob_er_legal_waere(self, brett, ret_schlaegt, zug):
        ausprobier_brett = Schachbrett()
        ausprobier_brett.brett = deepcopy(brett.brett)
        leeres_feld_figur = LeeresFeld(position=self.position, farbe='neutral')
        ausprobier_brett.setze_Figur(leeres_feld_figur)
        ausprobier_figur = Laeufer(position=zug, farbe=self.farbe)
        ausprobier_brett.setze_Figur(ausprobier_figur)
        if not ausprobier_brett.ist_Koenig_von_farbe_in_schach(self.farbe):
            ret_schlaegt.append(zug)


class TestSpringer():
    def test_happy_path(self, leeres_brett):
        '''Ein Springer bewegt sich in L-formen '''
        sut = Springer(farbe='weiss', position=Position(x=4, y=4))
        leeres_brett.setze_Figur(sut)
        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 8
        assert Position(x=5, y=6) in result.bewegt
        assert Position(x=5, y=2) in result.bewegt
        assert Position(x=3, y=6) in result.bewegt
        assert Position(x=3, y=2) in result.bewegt
        assert Position(x=6, y=5) in result.bewegt
        assert Position(x=6, y=3) in result.bewegt
        assert Position(x=2, y=5) in result.bewegt
        assert Position(x=2, y=3) in result.bewegt

    def test_ein_Springer_kann_nicht_rechts_vom_brett_springen(self, leeres_brett):
        '''Ein Springer kann nicht vom rechten Rand springen'''
        sut = Springer(farbe='weiss', position=Position(x=7, y=4))
        leeres_brett.setze_Figur(sut)
        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 4

        assert Position(x=6, y=6) in result.bewegt
        assert Position(x=6, y=2) in result.bewegt
        assert Position(x=5, y=5) in result.bewegt
        assert Position(x=5, y=3) in result.bewegt

    def test_ein_Springer_kann_nicht_links_vom_brett_springen(self, leeres_brett):
        '''Ein Springer kann nicht vom linken Rand springen'''
        sut = Springer(farbe='weiss', position=Position(x=0, y=4))
        leeres_brett.setze_Figur(sut)
        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 4
        assert Position(x=1, y=6) in result.bewegt
        assert Position(x=1, y=2) in result.bewegt
        assert Position(x=2, y=5) in result.bewegt
        assert Position(x=2, y=3) in result.bewegt

    def test_ein_Springer_kann_nicht_unten_vom_brett_springen(self, leeres_brett):
        '''Ein Springer kann nicht vom unteren Rand springen'''
        sut = Springer(farbe='weiss', position=Position(x=4, y=0))
        leeres_brett.setze_Figur(sut)
        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 4
        assert Position(x=5, y=2) in result.bewegt
        assert Position(x=3, y=2) in result.bewegt
        assert Position(x=6, y=1) in result.bewegt
        assert Position(x=2, y=1) in result.bewegt

    def test_ein_Springer_kann_nicht_oben_vom_brett_springen(self, leeres_brett):
        '''Ein Springer kann nicht vom oberen Rand springen'''
        sut = Springer(farbe='weiss', position=Position(x=4, y=7))
        leeres_brett.setze_Figur(sut)
        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 4
        assert Position(x=5, y=5) in result.bewegt
        assert Position(x=3, y=5) in result.bewegt
        assert Position(x=6, y=6) in result.bewegt
        assert Position(x=2, y=6) in result.bewegt

    @pytest.mark.parametrize("farbe,figurtyp"
        , [
                                 ('weiss', Laeufer),
                                 ('weiss', Koenig),
                                 ('weiss', Bauer),
                                 ('weiss', Turm),
                                 ('weiss', Springer),
                                 ('schwarz', Laeufer),
                                 ('schwarz', Koenig),
                                 ('schwarz', Bauer),
                                 ('schwarz', Turm),
                                 ('schwarz', Springer),  # TODO: Wenn Dame dazukommt, hier ergänzen
                             ])
    def test_springer_springt_ueber_verbuendete(self, leeres_brett, figurtyp, farbe):
        '''Ein Springer kann über verbündete Figuren springen'''
        sut = Springer(farbe=farbe, position=Position(x=4, y=4))
        leeres_brett.setze_Figur(sut)

        blocker1 = figurtyp(farbe=farbe, position=Position(x=3, y=3))
        leeres_brett.setze_Figur(blocker1)
        blocker2 = figurtyp(farbe=farbe, position=Position(x=3, y=4))
        leeres_brett.setze_Figur(blocker2)
        blocker3 = figurtyp(farbe=farbe, position=Position(x=3, y=5))
        leeres_brett.setze_Figur(blocker3)
        blocker4 = figurtyp(farbe=farbe, position=Position(x=5, y=3))
        leeres_brett.setze_Figur(blocker4)
        blocker5 = figurtyp(farbe=farbe, position=Position(x=5, y=4))
        leeres_brett.setze_Figur(blocker5)
        blocker6 = figurtyp(farbe=farbe, position=Position(x=5, y=5))
        leeres_brett.setze_Figur(blocker6)
        blocker7 = figurtyp(farbe=farbe, position=Position(x=4, y=3))
        leeres_brett.setze_Figur(blocker7)
        blocker8 = figurtyp(farbe=farbe, position=Position(x=4, y=5))
        leeres_brett.setze_Figur(blocker8)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 8
        assert Position(x=5, y=6) in result.bewegt
        assert Position(x=5, y=2) in result.bewegt
        assert Position(x=3, y=6) in result.bewegt
        assert Position(x=3, y=2) in result.bewegt
        assert Position(x=6, y=5) in result.bewegt
        assert Position(x=6, y=3) in result.bewegt
        assert Position(x=2, y=5) in result.bewegt
        assert Position(x=2, y=3) in result.bewegt

    @pytest.mark.parametrize("farbe,figurtyp"
        , [
                                 ('weiss', Laeufer),
                                 ('weiss', Koenig),
                                 ('weiss', Bauer),
                                 ('weiss', Turm),
                                 ('weiss', Springer),
                                 ('schwarz', Laeufer),
                                 ('schwarz', Koenig),
                                 ('schwarz', Bauer),
                                 ('schwarz', Turm),
                                 ('schwarz', Springer),  # TODO: Wenn Dame dazukommt, hier ergänzen
                             ])
    def test_springer_springt_ueber_gegner(self, leeres_brett, farbe, figurtyp):
        '''Ein Springer kann über Gegner springen'''
        sut = Springer(farbe=farbe, position=Position(x=4, y=4))
        leeres_brett.setze_Figur(sut)

        blocker1 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=3, y=3))
        leeres_brett.setze_Figur(blocker1)
        blocker2 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=3, y=4))
        leeres_brett.setze_Figur(blocker2)
        blocker3 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=3, y=5))
        leeres_brett.setze_Figur(blocker3)
        blocker4 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=5, y=3))
        leeres_brett.setze_Figur(blocker4)
        blocker5 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=5, y=4))
        leeres_brett.setze_Figur(blocker5)
        blocker6 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=5, y=5))
        leeres_brett.setze_Figur(blocker6)
        blocker7 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=4, y=3))
        leeres_brett.setze_Figur(blocker7)
        blocker8 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=4, y=5))
        leeres_brett.setze_Figur(blocker8)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.bewegt) == 8
        assert Position(x=5, y=6) in result.bewegt
        assert Position(x=5, y=2) in result.bewegt
        assert Position(x=3, y=6) in result.bewegt
        assert Position(x=3, y=2) in result.bewegt
        assert Position(x=6, y=5) in result.bewegt
        assert Position(x=6, y=3) in result.bewegt
        assert Position(x=2, y=5) in result.bewegt
        assert Position(x=2, y=3) in result.bewegt

    def test_springer_kann_verbuendete_nicht_schlagen(self, leeres_brett):
        '''Es ist nicht möglich seine eigenen Figuren zu schlagen'''
        farbe = 'weiss'
        figurtyp = Springer
        sut = Springer(farbe=farbe, position=Position(x=4, y=4))
        leeres_brett.setze_Figur(sut)

        blocker1 = figurtyp(farbe=farbe, position=Position(x=5, y=6))
        blocker2 = figurtyp(farbe=farbe, position=Position(x=5, y=2))
        blocker3 = figurtyp(farbe=farbe, position=Position(x=3, y=6))
        blocker4 = figurtyp(farbe=farbe, position=Position(x=3, y=2))
        blocker5 = figurtyp(farbe=farbe, position=Position(x=6, y=5))
        blocker6 = figurtyp(farbe=farbe, position=Position(x=6, y=3))
        blocker7 = figurtyp(farbe=farbe, position=Position(x=2, y=5))
        blocker8 = figurtyp(farbe=farbe, position=Position(x=2, y=3))
        leeres_brett.setze_Figur(blocker1)
        leeres_brett.setze_Figur(blocker2)
        leeres_brett.setze_Figur(blocker3)
        leeres_brett.setze_Figur(blocker4)
        leeres_brett.setze_Figur(blocker5)
        leeres_brett.setze_Figur(blocker6)
        leeres_brett.setze_Figur(blocker7)
        leeres_brett.setze_Figur(blocker8)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.schlaegt) == 0
        assert len(result.bewegt) == 0

    def test_springer_kann_gegner_schlagen(self, leeres_brett):
        '''Ein Springer kann gegnerische Figuren schlagen, wenn sie in seinen Bewegungsoptionen stehen'''
        farbe = 'weiss'
        figurtyp = Springer
        sut = Springer(farbe=farbe, position=Position(x=4, y=4))
        leeres_brett.setze_Figur(sut)

        blocker1 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=5, y=6))
        blocker2 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=5, y=2))
        blocker3 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=3, y=6))
        blocker4 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=3, y=2))
        blocker5 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=6, y=5))
        blocker6 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=6, y=3))
        blocker7 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=2, y=5))
        blocker8 = figurtyp(farbe=gegner_farbe(sut), position=Position(x=2, y=3))
        leeres_brett.setze_Figur(blocker1)
        leeres_brett.setze_Figur(blocker2)
        leeres_brett.setze_Figur(blocker3)
        leeres_brett.setze_Figur(blocker4)
        leeres_brett.setze_Figur(blocker5)
        leeres_brett.setze_Figur(blocker6)
        leeres_brett.setze_Figur(blocker7)
        leeres_brett.setze_Figur(blocker8)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.schlaegt) == 8
        assert len(result.bewegt) == 0

        assert Position(x=5, y=6) in result.schlaegt
        assert Position(x=5, y=2) in result.schlaegt
        assert Position(x=3, y=6) in result.schlaegt
        assert Position(x=3, y=2) in result.schlaegt
        assert Position(x=6, y=5) in result.schlaegt
        assert Position(x=6, y=3) in result.schlaegt
        assert Position(x=2, y=5) in result.schlaegt
        assert Position(x=2, y=3) in result.schlaegt

    def test_springer_kann_sich_nicht_bewegen_wenn_entdecktes_schach(self, leeres_brett):
        '''Wenn der Springer ein Schach durch seinen Körper blockiert, dann gibt es keine legalen Züge'''
        farbe = 'weiss'
        figurtyp = Springer
        sut = Springer(farbe=farbe, position=Position(x=4, y=4))
        leeres_brett.setze_Figur(sut)

        koenig = Koenig(farbe=farbe, position=Position(x=5, y=4))
        leeres_brett.setze_Figur(koenig)

        angreifer = Turm(farbe=gegner_farbe(sut), position=Position(x=3, y=4))
        leeres_brett.setze_Figur(angreifer)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.schlaegt) == 0
        assert len(result.bewegt) == 0

    def test_springer_kann_sich_nur_in_schach_verhinderte_position_bewegen(self, leeres_brett):
        '''Wenn der Springer in den Weg einer anderen Figuren sich bewegen kann um ein Schach zu verhindern, dann ist das ein legaler Zug'''
        farbe = 'weiss'
        figurtyp = Springer
        sut = Springer(farbe=farbe, position=Position(x=5, y=6))
        leeres_brett.setze_Figur(sut)

        koenig = Koenig(farbe=farbe, position=Position(x=5, y=4))
        leeres_brett.setze_Figur(koenig)

        angreifer = Turm(farbe=gegner_farbe(sut), position=Position(x=3, y=4))
        leeres_brett.setze_Figur(angreifer)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.schlaegt) == 0
        assert len(result.bewegt) == 1
        assert Position(x=4, y=4) in result.schlaegt

    def test_springer_darf_sich_nicht_bewegen_wenn_Koenig_in_Schach(self, leeres_brett):
        '''Wenn der könig im Schach ist und der Springer es nicht verhindern kann, dann hat er keine legalen Züge'''
        farbe = 'weiss'
        figurtyp = Springer
        sut = Springer(farbe=farbe, position=Position(x=5, y=6))
        leeres_brett.setze_Figur(sut)

        koenig = Koenig(farbe=farbe, position=Position(x=4, y=4))
        leeres_brett.setze_Figur(koenig)

        angreifer = Turm(farbe=gegner_farbe(sut), position=Position(x=3, y=4))
        leeres_brett.setze_Figur(angreifer)

        # Act
        result = sut.moegliche_zuege(leeres_brett)

        # Assert
        assert len(result.schlaegt) == 0
        assert len(result.bewegt) == 0
